"""Small FastAPI application around the offline detector."""
from __future__ import annotations
import json, sqlite3, uuid, os, time, hmac, secrets
import logging
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, File, HTTPException, UploadFile, Query, Request, Response
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .ensemble import analyze
from .rules import rule_report
from .providers import GeminiProvider
from .calibration import decide
from .gateway import GatewayRequest, inspect as inspect_gateway
from .transformer import TransformerProvider
from .policy import PROFILES, evaluate_policy
from .rag_demo import secure_retrieve
from . import reviews, workspaces, policy_lifecycle, auth, jobs, agents
from .model_registry import entries as model_registry_entries
from .database import health as database_health
from . import infra, metrics
from .inference_worker import InferenceWorker
from .tool_firewall import ToolFirewall
from .dlp import inspect as inspect_sensitive
from . import context_security
from . import approvals
from .multi_agent import SecureWorkflow
from .research.experiments import ensure as experiments_ensure,create as experiment_create,get as experiment_get
from .mlops.model_lifecycle import ensure as lifecycle_ensure,register as lifecycle_register,get as lifecycle_get,validate as lifecycle_validate,transition as lifecycle_transition
from .logging_utils import configure_logging

configure_logging()
logger = logging.getLogger("llmguard.api")
inference_worker = InferenceWorker()

DB_PATH = Path(os.getenv("LLMGUARD_DB_PATH", "llmguard.sqlite3"))
MAX_DOCUMENT_BYTES = 5_000_000
MAX_BATCH_ITEM_CHARS = 100_000
app = FastAPI(title="LLMGuard AI", version="2.0.0rc1", description="Prompt injection and agent action risk analysis; detection is not authorization.")
app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("LLMGUARD_FRONTEND_ORIGIN", "http://localhost:5173")], allow_credentials=True, allow_methods=["GET","POST","PATCH","DELETE","OPTIONS"], allow_headers=["*"])
AUTH_COOKIE = "llmguard_session"

@app.middleware("http")
async def optional_local_api_key(request: Request, call_next):
    """Protect API routes when an authorized non-loopback deployment configures a key."""
    if request.url.path.startswith(("/api/", "/gateway/")):
        client = request.client.host if request.client else "unknown"
        if not infra.rate_limiter.allow(f"ip:{client}"):
            return JSONResponse(status_code=429, content={"detail": "rate limit exceeded"})
    configured = os.getenv("LLMGUARD_API_KEY")
    bearer = request.headers.get("Authorization", "")
    if bearer.startswith("Bearer "):
        conn = db()
        token=bearer[7:]; project_auth = workspaces.authenticate(conn, token)
        agent_auth = agents.authenticate(conn, token) if not project_auth else None
        conn.close()
        if not project_auth and not agent_auth:
            return JSONResponse(status_code=401, content={"detail": "invalid, expired or revoked project credential"})
        if project_auth: request.state.project_auth = project_auth
        if agent_auth: request.state.agent_auth = agent_auth
    raw_session = request.cookies.get(AUTH_COOKIE)
    if raw_session:
        conn = db(); identity = auth.session(conn, raw_session); conn.close()
        if identity: request.state.identity = identity; request.state.session_raw = raw_session
    state_changing = request.method in {"POST", "PATCH", "DELETE", "PUT"}
    auth_route = request.url.path.startswith("/api/v1/auth/")
    if state_changing and raw_session and not auth_route:
        identity = getattr(request.state, "identity", None)
        csrf = request.headers.get("X-CSRF-Token", "")
        if not identity or not hmac.compare_digest(auth.token_hash(csrf), identity["csrf_hash"]):
            return JSONResponse(status_code=403, content={"detail": "CSRF validation failed"})
    auth_required = os.getenv("LLMGUARD_REQUIRE_AUTH", "false").lower() == "true"
    protected_application_route = request.url.path.startswith("/api/v1/") and not auth_route
    if auth_required and protected_application_route and not getattr(request.state, "identity", None) and not getattr(request.state, "project_auth", None) and not getattr(request.state, "agent_auth", None):
        return JSONResponse(status_code=401, content={"detail": "authentication required"})
    protected = request.url.path.startswith(("/api/", "/gateway/")) and request.url.path != "/api/health"
    if configured and protected and not hmac.compare_digest(request.headers.get("X-LLMGuard-API-Key", ""), configured):
        return JSONResponse(status_code=401, content={"detail": "API authentication required"})
    return await call_next(request)

@app.middleware("http")
async def request_metadata(request: Request, call_next):
    request_id=str(uuid.uuid4()); started=time.perf_counter()
    response=await call_next(request); elapsed=(time.perf_counter()-started)*1000
    response.headers["X-Request-ID"]=request_id
    response.headers["X-Process-Time-Ms"]=str(round(elapsed,3)); metrics.observe(elapsed, response.status_code)
    logger.info("request_complete method=%s path=%s status=%s duration_ms=%.3f request_id=%s", request.method, request.url.path, response.status_code, elapsed, request_id)
    return response

class PromptRequest(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)
class BatchRequest(BaseModel):
    texts: List[str] = Field(min_length=1, max_length=100)
class ContextualRequest(PromptRequest):
    external_consent: bool = False
class RagRequest(BaseModel):
    query: str = Field(min_length=1, max_length=10_000)
    retrieved_context: str = Field(min_length=1, max_length=100_000)
class ScanResponse(BaseModel):
    scan_id: str
    kind: str
    result: dict

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS scans (id TEXT PRIMARY KEY, kind TEXT NOT NULL, result TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    workspaces.ensure(conn)
    policy_lifecycle.ensure(conn)
    auth.ensure(conn)
    jobs.ensure(conn)
    agents.ensure(conn)
    ToolFirewall(conn).ensure()
    context_security.ensure(conn)
    approvals.ensure(conn)
    experiments_ensure(conn)
    lifecycle_ensure(conn)
    return conn
def save(kind: str, result: dict, project_id: Optional[str] = None) -> str:
    scan_id = str(uuid.uuid4())
    conn = db(); conn.execute("INSERT INTO scans(id,kind,result,project_id) VALUES(?,?,?,?)", (scan_id, kind, json.dumps(result), project_id)); conn.commit(); conn.close()
    return scan_id

def require_project_in_org(request: Request, organization_id: str, project_id: str, permission: str) -> dict:
    identity = require_org_permission(request, organization_id, permission); conn = db(); row = conn.execute("SELECT project_id FROM projects WHERE project_id=? AND organization_id=? AND active=1", (project_id, organization_id)).fetchone(); conn.close()
    if not row: raise HTTPException(404, "project not found")
    return identity

def authorize_project_request(request: Request, project_id: str, permission: str = "scan:read") -> None:
    identity = getattr(request.state, "identity", None)
    if not identity: return
    conn = db(); row = conn.execute("SELECT organization_id FROM projects WHERE project_id=?", (project_id,)).fetchone()
    allowed = bool(row and row[0] and auth.has_permission(conn, identity["user_id"], row[0], permission)); conn.close()
    if not allowed: raise HTTPException(403, "project is outside the authenticated organization scope")

def accessible_project_ids(conn: sqlite3.Connection, user_id: str) -> list[str]:
    return [row[0] for row in conn.execute("SELECT p.project_id FROM projects p JOIN memberships m ON m.organization_id=p.organization_id WHERE m.user_id=? AND m.status='active'", (user_id,)).fetchall()]

def authorize_agent_request(request: Request, agent_id: str, scope: str | None = None) -> dict:
    agent_auth=getattr(request.state,'agent_auth',None)
    if agent_auth:
        if agent_auth['agent_id'] != agent_id or (scope and scope not in agent_auth['scopes']): raise HTTPException(403,'agent credential is not authorized for this operation')
        return agent_auth
    identity=require_identity(request); conn=db(); agent=agents.get(conn,agent_id)
    if not agent or not auth.has_permission(conn,identity['user_id'],agent['organization_id'],'scan:read'):
        conn.close(); raise HTTPException(403,'agent is outside the authenticated organization scope')
    conn.close(); return {'agent_id':agent_id,'user_id':identity['user_id']}

@app.get("/api/health")
def health(): return {"status": "ok", "offline_detector": True}

@app.get("/api/health/liveness")
def liveness(): return {"status": "alive"}

@app.get("/api/health/readiness")
def readiness():
    database = database_health()
    return {"status": "ready" if database.available else "degraded", "database": database.__dict__, "redis": infra.status()["redis"]}

@app.get("/api/v1/infrastructure/health")
def infrastructure_health(request: Request):
    require_identity(request)
    database = database_health()
    return {"database": database.__dict__, "infrastructure": infra.status(), "metrics": metrics.snapshot(), "model": TransformerProvider().status().__dict__, "worker": inference_worker.status()}

@app.get("/metrics", response_class=PlainTextResponse)
def prometheus_metrics(request: Request):
    require_identity(request)
    return metrics.prometheus()

@app.post("/api/v1/jobs", status_code=202)
def submit_job(payload: dict, request: Request):
    identity = require_identity(request)
    project_id = str(payload.get("project_id", "")); authorize_project_request(request, project_id, "scan:run")
    conn = db(); project = conn.execute("SELECT organization_id FROM projects WHERE project_id=? AND active=1", (project_id,)).fetchone()
    if not project: conn.close(); raise HTTPException(404, "project not found")
    try:
        item = jobs.submit(conn, project_id, project[0], identity["user_id"], str(payload.get("job_type", "prompt")), str(payload.get("text", "")), payload.get("idempotency_key"))
        return item
    except ValueError as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.get("/api/v1/jobs")
def list_jobs(request: Request, project_id: Optional[str] = None):
    identity = require_identity(request); conn = db(); project_ids = accessible_project_ids(conn, identity["user_id"])
    if project_id:
        if project_id not in project_ids: conn.close(); raise HTTPException(403, "project is outside the authenticated organization scope")
        project_ids = [project_id]
    result = jobs.list_jobs(conn, project_ids); conn.close(); return {"jobs": result}

@app.get("/api/v1/jobs/{job_id}")
def get_job(job_id: str, request: Request):
    require_identity(request); conn = db(); item = jobs.get(conn, job_id)
    if not item: conn.close(); raise HTTPException(404, "job not found")
    authorize_project_request(request, item["project_id"], "scan:read"); conn.close(); return item

@app.post("/api/v1/jobs/{job_id}/cancel")
def cancel_job(job_id: str, request: Request):
    require_identity(request); conn = db(); item = jobs.get(conn, job_id)
    if not item: conn.close(); raise HTTPException(404, "job not found")
    authorize_project_request(request, item["project_id"], "scan:run")
    try: return jobs.cancel(conn, job_id)
    except ValueError as exc: raise HTTPException(409, str(exc))
    finally: conn.close()

def require_identity(request: Request) -> dict:
    identity = getattr(request.state, "identity", None)
    if not identity: raise HTTPException(401, "authentication required")
    return identity

def require_org_permission(request: Request, organization_id: str, permission: str) -> dict:
    identity = require_identity(request); conn = db()
    allowed = auth.has_permission(conn, identity["user_id"], organization_id, permission); conn.close()
    if not allowed: raise HTTPException(403, "insufficient organization permission")
    return identity

@app.post("/api/v1/auth/register", status_code=201)
def register(payload: dict):
    conn = db()
    try:
        result = auth.register(conn, str(payload.get("email", "")), str(payload.get("display_name", "")), str(payload.get("password", "")))
        auth.audit(conn, result["user_id"], result["organization_id"], "account.registration", "success", None)
        return result
    except ValueError as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.post("/api/v1/auth/login")
def login(payload: dict, response: Response):
    conn = db()
    try:
        user, raw, csrf = auth.login(conn, str(payload.get("email", "")), str(payload.get("password", "")))
        auth.audit(conn, user["user_id"], None, "authentication.login", "success", None)
        response.set_cookie(AUTH_COOKIE, raw, httponly=True, secure=os.getenv("LLMGUARD_COOKIE_SECURE", "false").lower() == "true", samesite="lax", max_age=auth.SESSION_TTL_HOURS * 3600, path="/")
        return {"user": user, "csrf_token": csrf, "expires_in_seconds": auth.SESSION_TTL_HOURS * 3600}
    except PermissionError:
        raise HTTPException(401, "invalid email or password")
    finally: conn.close()

@app.post("/api/v1/auth/logout")
def logout(request: Request, response: Response):
    identity = require_identity(request); conn = db(); auth.revoke(conn, request.state.session_raw); auth.audit(conn, identity["user_id"], None, "authentication.logout", "success", request.headers.get("X-Request-ID")); conn.close(); response.delete_cookie(AUTH_COOKIE, path="/"); return {"status": "logged_out"}

@app.get("/api/v1/auth/me")
def me(request: Request):
    identity = require_identity(request); conn = db(); memberships = conn.execute("SELECT organization_id,role,status FROM memberships WHERE user_id=? AND status='active'", (identity["user_id"],)).fetchall(); conn.close()
    return {"user": identity["user"], "organizations": [{"organization_id": x[0], "role": x[1], "status": x[2]} for x in memberships]}

@app.get("/api/v1/auth/sessions")
def active_sessions(request: Request):
    identity = require_identity(request); conn = db(); result = auth.sessions(conn, identity["user_id"]); conn.close(); return {"sessions": result}

@app.delete("/api/v1/auth/sessions/{session_id}", status_code=204)
def revoke_active_session(request: Request, session_id: str):
    identity = require_identity(request); conn = db()
    if not auth.revoke_session(conn, identity["user_id"], session_id): conn.close(); raise HTTPException(404, "session not found")
    auth.audit(conn, identity["user_id"], None, "authentication.session_revoke", "success", request.headers.get("X-Request-ID"), target=session_id); conn.close()

@app.post("/api/v1/auth/password")
def change_password(request: Request, payload: dict, response: Response):
    identity = require_identity(request); password = str(payload.get("password", "")); auth.validate_password(password); conn = db(); conn.execute("UPDATE users SET password_hash=? WHERE user_id=?", (auth.PASSWORD_HASHER.hash(password), identity["user_id"])); auth.revoke_all(conn, identity["user_id"]); auth.audit(conn, identity["user_id"], None, "account.password_change", "success", request.headers.get("X-Request-ID")); conn.close(); response.delete_cookie(AUTH_COOKIE, path="/"); return {"status": "password_changed", "sessions_revoked": True}

@app.get("/api/v1/organizations")
def organizations(request: Request):
    identity = require_identity(request); conn = db(); rows = conn.execute("SELECT o.organization_id,o.name,o.slug,o.status,m.role FROM organizations o JOIN memberships m ON m.organization_id=o.organization_id WHERE m.user_id=? AND m.status='active'", (identity["user_id"],)).fetchall(); conn.close(); return {"organizations": [{"organization_id": x[0], "name": x[1], "slug": x[2], "status": x[3], "role": x[4]} for x in rows]}

@app.post("/api/v1/organizations", status_code=201)
def create_organization(request: Request, payload: dict):
    identity = require_identity(request); name = str(payload.get("name", "")).strip()
    if not name or len(name) > 100: raise HTTPException(422, "organization name must be 1-100 characters")
    conn = db(); oid, stamp = str(uuid.uuid4()), auth.now(); slug = name.lower().replace(" ", "-")[:40] + "-" + secrets.token_hex(3)
    conn.execute("INSERT INTO organizations VALUES(?,?,?,?,?)", (oid, name, slug, "active", stamp)); conn.execute("INSERT INTO memberships VALUES(?,?,?,?,?,?)", (str(uuid.uuid4()), identity["user_id"], oid, "owner", "active", stamp)); auth.audit(conn, identity["user_id"], oid, "organization.creation", "success", request.headers.get("X-Request-ID")); conn.commit(); conn.close(); return {"organization_id": oid, "name": name, "slug": slug, "role": "owner"}

@app.get("/api/v1/organizations/{organization_id}/members")
def members(request: Request, organization_id: str):
    require_org_permission(request, organization_id, "membership:manage"); conn = db(); rows = conn.execute("SELECT u.user_id,u.email,u.display_name,m.role,m.status FROM users u JOIN memberships m ON m.user_id=u.user_id WHERE m.organization_id=?", (organization_id,)).fetchall(); conn.close(); return {"members": [{"user_id": x[0], "email": x[1], "display_name": x[2], "role": x[3], "status": x[4]} for x in rows]}

@app.get("/api/v1/organizations/{organization_id}/audit-events")
def audit_events(request: Request, organization_id: str):
    require_org_permission(request, organization_id, "membership:manage"); conn = db(); rows = conn.execute("SELECT event_id,created_at,actor_user_id,organization_id,project_id,action,target_resource,outcome,request_id FROM audit_events WHERE organization_id=? ORDER BY created_at DESC LIMIT 200", (organization_id,)).fetchall(); conn.close()
    return {"events": [{"event_id": x[0], "created_at": x[1], "actor_user_id": x[2], "organization_id": x[3], "project_id": x[4], "action": x[5], "target_resource": x[6], "outcome": x[7], "request_id": x[8]} for x in rows]}

@app.get("/api/v1/organizations/{organization_id}/projects")
def organization_projects(request: Request, organization_id: str):
    require_org_permission(request, organization_id, "scan:read"); conn = db(); rows = conn.execute("SELECT project_id FROM projects WHERE organization_id=? AND active=1", (organization_id,)).fetchall(); result = [workspaces.project(conn, row[0]) for row in rows]; conn.close(); return {"projects": result}

@app.post("/api/v1/organizations/{organization_id}/projects", status_code=201)
def organization_create_project(request: Request, organization_id: str, payload: dict):
    require_org_permission(request, organization_id, "project:create"); conn = db()
    try:
        result = workspaces.create_project(conn, str(payload.get("name", "")), str(payload.get("description", "")), str(payload.get("category", "general_assistant")), str(payload.get("default_policy", "general_assistant")), organization_id)
        conn.commit(); return result
    except ValueError as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.post("/api/v1/organizations/{organization_id}/projects/{project_id}/analyze/prompt", response_model=ScanResponse)
def organization_prompt(request: Request, organization_id: str, project_id: str, req: PromptRequest):
    require_project_in_org(request, organization_id, project_id, "scan:run")
    result = analyze(req.text); return {"scan_id": save("prompt", result, project_id), "kind": "prompt", "result": result}

@app.get("/api/v1/organizations/{organization_id}/projects/{project_id}/scans")
def organization_scans(request: Request, organization_id: str, project_id: str):
    require_project_in_org(request, organization_id, project_id, "scan:read")
    conn = db(); rows = conn.execute("SELECT id,kind,result,created_at FROM scans WHERE project_id=? ORDER BY created_at DESC LIMIT 100", (project_id,)).fetchall(); conn.close()
    return {"scans": [{"scan_id": row[0], "kind": row[1], "result": json.loads(row[2]), "created_at": row[3]} for row in rows]}

@app.post("/api/v1/organizations/{organization_id}/invitations", status_code=201)
def invite_member(request: Request, organization_id: str, payload: dict):
    identity = require_org_permission(request, organization_id, "membership:manage"); conn = db()
    try:
        invitation, token = auth.create_invitation(conn, organization_id, str(payload.get("email", "")), str(payload.get("role", "developer")), identity["user_id"])
        auth.audit(conn, identity["user_id"], organization_id, "membership.invitation", "success", request.headers.get("X-Request-ID"), target=invitation["invitation_id"])
        return {"invitation": invitation, "local_token": token, "warning": "Local demonstration token; do not expose it to unauthorized users."}
    except ValueError as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.post("/api/v1/organizations/invitations/accept")
def accept_invitation(request: Request, payload: dict):
    identity = require_identity(request); conn = db()
    try: return auth.accept_invitation(conn, str(payload.get("token", "")), identity["user_id"], identity["user"]["email"])
    except PermissionError as exc: raise HTTPException(403, str(exc))
    finally: conn.close()

def auth_project(request: Request, required_scope: str | None = None) -> str:
    auth = getattr(request.state, "project_auth", None)
    if auth:
        if required_scope and required_scope not in auth["scopes"]:
            raise HTTPException(403, "credential scope is not permitted for this operation")
        return auth["project_id"]
    project_id = request.headers.get("X-LLMGuard-Project")
    conn = db()
    project_id = project_id or workspaces.default_project(conn)
    if not workspaces.project(conn, project_id):
        conn.close(); raise HTTPException(404, "project not found")
    conn.close(); return project_id

@app.get("/api/v1/projects")
def projects(request: Request):
    conn = db()
    identity = getattr(request.state, "identity", None)
    result = workspaces.list_projects(conn)
    if identity:
        allowed = set(accessible_project_ids(conn, identity["user_id"]))
        result = [item for item in result if item.get("project_id") in allowed]
    conn.close(); return {"projects": result}

@app.post("/api/v1/agents", status_code=201)
def create_agent(payload: dict, request: Request):
    identity=require_identity(request); project_id=str(payload.get('project_id','')); conn=db(); project=conn.execute("SELECT organization_id FROM projects WHERE project_id=? AND active=1",(project_id,)).fetchone()
    if not project: conn.close(); raise HTTPException(404,'project not found')
    require_org_permission(request,project[0],'project:manage')
    try: return agents.create(conn,project[0],project_id,identity['user_id'],payload)
    except ValueError as exc: raise HTTPException(422,str(exc))
    finally: conn.close()

@app.get("/api/v1/agents")
def list_agents_endpoint(request: Request):
    identity=require_identity(request); conn=db(); return_value=agents.list_agents(conn,accessible_project_ids(conn,identity['user_id'])); conn.close(); return {'agents':return_value}

@app.get("/api/v1/agents/{agent_id}")
def get_agent(agent_id: str, request: Request):
    authorize_agent_request(request,agent_id); conn=db(); item=agents.get(conn,agent_id); conn.close()
    if not item: raise HTTPException(404,'agent not found')
    return item

@app.patch("/api/v1/agents/{agent_id}")
def update_agent(agent_id: str, payload: dict, request: Request):
    identity=require_identity(request); conn=db(); item=agents.get(conn,agent_id)
    if not item: conn.close(); raise HTTPException(404,'agent not found')
    require_org_permission(request,item['organization_id'],'project:manage')
    try: return agents.update(conn,agent_id,payload)
    except ValueError as exc: raise HTTPException(422,str(exc))
    finally: conn.close()

@app.post("/api/v1/agents/{agent_id}/disable")
def disable_agent(agent_id: str, request: Request):
    return update_agent(agent_id,{'status':'disabled'},request)

@app.post("/api/v1/agents/{agent_id}/credentials",status_code=201)
def create_agent_credential(agent_id: str, payload: dict, request: Request):
    identity=require_identity(request); conn=db(); item=agents.get(conn,agent_id)
    if not item: conn.close(); raise HTTPException(404,'agent not found')
    require_org_permission(request,item['organization_id'],'credential:manage')
    try: result,secret=agents.credential(conn,item,str(payload.get('name','agent credential')),list(payload.get('scopes',['agent:invoke','tool:request'])),payload.get('expires_at')); return {'credential':result,'secret':secret,'warning':'Store this secret now; it will not be returned again.'}
    except ValueError as exc: raise HTTPException(422,str(exc))
    finally: conn.close()

@app.post('/api/v1/tools',status_code=201)
def register_tool(payload: dict, request: Request):
    identity=require_identity(request); project_id=str(payload.get('project_id','')); conn=db(); project=conn.execute('SELECT organization_id FROM projects WHERE project_id=? AND active=1',(project_id,)).fetchone()
    if not project: conn.close(); raise HTTPException(404,'project not found')
    require_org_permission(request,project[0],'project:manage')
    definition={**payload,'organization_id':project[0],'project_id':project_id}
    try: ToolFirewall(conn).register(definition); return {'tool_id':definition.get('tool_id'),'status':'registered'}
    except ValueError as exc: raise HTTPException(422,str(exc))
    finally: conn.close()

@app.get('/api/v1/tools')
def list_tools(request: Request):
    identity=require_identity(request); conn=db(); ids=accessible_project_ids(conn,identity['user_id']);
    if not ids: conn.close(); return {'tools':[]}
    marks=','.join('?'*len(ids)); rows=conn.execute(f'SELECT tool_id,organization_id,project_id,name,description,version,required_scope,risk_classification,side_effect,approval_required,enabled FROM tools WHERE project_id IN ({marks})',ids).fetchall();conn.close()
    keys=('tool_id','organization_id','project_id','name','description','version','required_scope','risk_classification','side_effect','approval_required','enabled');return {'tools':[dict(zip(keys,row)) for row in rows]}

@app.post('/api/v1/tools/authorize')
def authorize_tool(payload: dict, request: Request):
    agent_id=str(payload.get('agent_id','')); agent=authorize_agent_request(request,agent_id,'tool:request'); conn=db()
    if not getattr(request.state,'agent_auth',None): raise HTTPException(403,'agent credential required for tool authorization')
    result=ToolFirewall(conn).decide(agent,str(payload.get('tool_id','')),payload.get('arguments',{}),str(payload.get('policy_version','default')));conn.close();return result

@app.post('/api/v1/privacy/inspect')
def privacy_inspect(payload: dict, request: Request):
    require_identity(request)
    try: return inspect_sensitive(str(payload.get('text','')))
    except ValueError as exc: raise HTTPException(422,str(exc))

@app.post('/api/v1/context/propose',status_code=201)
def propose_context(payload: dict, request: Request):
    identity=require_identity(request); project_id=str(payload.get('project_id','')); authorize_project_request(request,project_id,'scan:run');conn=db(); project=conn.execute('SELECT organization_id FROM projects WHERE project_id=?',(project_id,)).fetchone()
    if not project:conn.close();raise HTTPException(404,'project not found')
    try:return context_security.propose(conn,project[0],project_id,payload.get('agent_id'),str(payload.get('source_category','retrieved_document')),str(payload.get('source_reference','local')),str(payload.get('text','')),bool(payload.get('retain_raw',False)),payload.get('expires_at'))
    except ValueError as exc:raise HTTPException(422,str(exc))
    finally:conn.close()

@app.get('/api/v1/context')
def list_context(request: Request):
    identity=require_identity(request);conn=db();result=context_security.list_records(conn,accessible_project_ids(conn,identity['user_id']));conn.close();return {'contexts':result}

@app.get('/api/v1/approvals')
def list_approvals(request: Request):
    identity=require_identity(request);conn=db();ids=accessible_project_ids(conn,identity['user_id']);
    if not ids:conn.close();return {'approvals':[]}
    marks=','.join('?'*len(ids));rows=conn.execute(f'SELECT approval_id FROM approvals WHERE project_id IN ({marks}) ORDER BY created_at DESC',ids).fetchall();result=[approvals.get(conn,r[0]) for r in rows];conn.close();return {'approvals':result}

@app.post('/api/v1/approvals/{approval_id}/decision')
def approval_decision(approval_id:str,payload:dict,request:Request):
    identity=require_identity(request);conn=db();item=approvals.get(conn,approval_id)
    if not item:conn.close();raise HTTPException(404,'approval not found')
    require_org_permission(request,item['organization_id'],'review:decide')
    try:return approvals.transition(conn,approval_id,str(payload.get('status','')),identity['user_id'],str(payload.get('rationale','')))
    except (KeyError,ValueError) as exc:raise HTTPException(409,str(exc))
    finally:conn.close()

@app.post('/api/v1/agent-workflows/demo')
def demo_agent_workflow(payload:dict,request:Request):
    require_identity(request)
    return SecureWorkflow().run(str(payload.get('query','Summarize the local report')),str(payload.get('context','Local synthetic report: revenue increased 10 percent.')),str(payload.get('scenario','benign')))

@app.get('/api/v1/research/summary')
def research_summary(request: Request):
    require_identity(request)
    def read(name):
        path=Path('reports')/name
        return json.loads(path.read_text()) if path.exists() else None
    return {'baseline':read('research-baseline.json'),'classical':read('classical-model-comparison.json'),'embeddings':read('embedding-evaluation.json'),'robustness':read('robustness-evaluation.json'),'ablation':read('ablation-results.json')}

@app.post('/api/v1/research/experiments',status_code=201)
def register_experiment(payload:dict,request:Request):
    require_identity(request);project_id=str(payload.get('project_id',''));authorize_project_request(request,project_id,'analytics:read');conn=db();project=conn.execute('SELECT organization_id FROM projects WHERE project_id=?',(project_id,)).fetchone()
    if not project:conn.close();raise HTTPException(404,'project not found')
    try:return experiment_create(conn,project[0],project_id,payload)
    except ValueError as exc:raise HTTPException(422,str(exc))
    finally:conn.close()

@app.get('/api/v1/research/experiments/{experiment_id}')
def get_experiment(experiment_id:str,request:Request):
    require_identity(request);conn=db();item=experiment_get(conn,experiment_id)
    if not item:conn.close();raise HTTPException(404,'experiment not found')
    authorize_project_request(request,item['project_id'],'analytics:read');conn.close();return item

@app.get('/api/v1/mlops/summary')
def mlops_summary(request:Request):
    require_identity(request);conn=db();rows=conn.execute('SELECT model_id,model_name,version,architecture,status,dataset_revision,created_at,approval_actor,approval_reason FROM model_versions ORDER BY created_at DESC').fetchall();conn.close();keys=('model_id','model_name','version','architecture','status','dataset_revision','created_at','approval_actor','approval_reason');
    return {'models':[dict(zip(keys,row)) for row in rows],'runs':json.loads((Path('reports')/'mlflow-runs.json').read_text()) if (Path('reports')/'mlflow-runs.json').exists() else None,'drift':json.loads((Path('reports')/'drift-evaluation.json').read_text()) if (Path('reports')/'drift-evaluation.json').exists() else None}

@app.post('/api/v1/mlops/models',status_code=201)
def register_model(payload:dict,request:Request):
    require_identity(request);project_id=str(payload.get('project_id',''));authorize_project_request(request,project_id,'analytics:read');conn=db();
    try:return lifecycle_register(conn,payload)
    finally:conn.close()

@app.post('/api/v1/mlops/models/{model_id}/validate')
def validate_model(model_id:str,payload:dict,request:Request):
    identity=require_identity(request);conn=db();item=lifecycle_get(conn,model_id)
    if not item:conn.close();raise HTTPException(404,'model not found')
    try:return lifecycle_validate(conn,model_id,payload.get('metrics',{}),payload.get('gates',{}))
    except (KeyError,ValueError) as exc:raise HTTPException(409,str(exc))
    finally:conn.close()

@app.post('/api/v1/mlops/models/{model_id}/transition')
def transition_model(model_id:str,payload:dict,request:Request):
    identity=require_identity(request);conn=db();item=lifecycle_get(conn,model_id)
    if not item:conn.close();raise HTTPException(404,'model not found')
    try:return lifecycle_transition(conn,model_id,str(payload.get('status','')),identity['user_id'],str(payload.get('reason','')))
    except (KeyError,ValueError) as exc:raise HTTPException(409,str(exc))
    finally:conn.close()

@app.post("/api/v1/projects", status_code=201)
def create_project(payload: dict):
    conn = db()
    try:
        result = workspaces.create_project(conn, str(payload.get("name", "")), str(payload.get("description", "")), str(payload.get("category", "general_assistant")), str(payload.get("default_policy", "general_assistant")))
        conn.commit(); return result
    except ValueError as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.get("/api/v1/projects/{project_id}")
def get_project(project_id: str, request: Request):
    authorize_project_request(request, project_id, "scan:read")
    conn = db(); result = workspaces.project(conn, project_id); conn.close()
    if not result: raise HTTPException(404, "project not found")
    return result

@app.get("/api/v1/projects/{project_id}/credentials")
def credentials(project_id: str, request: Request):
    authorize_project_request(request, project_id, "credential:manage")
    conn = db()
    project = workspaces.project(conn, project_id)
    if not project: conn.close(); raise HTTPException(404, "project not found")
    if project.get("organization_id"): require_org_permission(request, project["organization_id"], "credential:manage")
    result = workspaces.list_keys(conn, project_id); conn.close(); return {"credentials": result}

@app.post("/api/v1/projects/{project_id}/credentials", status_code=201)
def create_credential(project_id: str, payload: dict, request: Request):
    authorize_project_request(request, project_id, "credential:manage")
    conn = db()
    try:
        project = workspaces.project(conn, project_id)
        if project and project.get("organization_id"): identity = require_org_permission(request, project["organization_id"], "credential:manage")["user_id"]
        else: identity = getattr(request.state, "identity", {}).get("user_id")
        result, token = workspaces.create_key(conn, project_id, str(payload.get("name", "local integration")), list(payload.get("scopes", ["analyze:prompt"])), payload.get("expires_at"), identity)
        conn.commit(); return {"credential": result, "secret": token, "warning": "Store this secret now; it will not be returned again."}
    except KeyError as exc: raise HTTPException(404, str(exc))
    except ValueError as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.delete("/api/v1/projects/{project_id}/credentials/{key_id}", status_code=204)
def revoke_credential(project_id: str, key_id: str, request: Request):
    authorize_project_request(request, project_id, "credential:manage")
    conn = db()
    project = workspaces.project(conn, project_id)
    if project and project.get("organization_id"): require_org_permission(request, project["organization_id"], "credential:manage")
    if not workspaces.revoke(conn, key_id, project_id): conn.close(); raise HTTPException(404, "credential not found or already revoked")
    conn.close()
@app.get("/api/v1/models")
def models(request: Request):
    if getattr(request.state, "project_auth", None): auth_project(request, "read:models")
    transformer=TransformerProvider().status()
    return {"models": [{"name": "rules", "status": "available"}, {"name": "linear_svm", "status": "available"}, {"name": transformer.model_name, "status": "available" if transformer.available else "unavailable", "device": transformer.device, "reason": transformer.reason}]}

@app.get("/api/v1/model-registry")
def model_registry():
    return {"models": model_registry_entries(), "research_metrics_source": "evaluation/external_benchmark_full_report.json"}
@app.get("/api/v1/providers/gemini/status")
def gemini_status(): return GeminiProvider().status().__dict__
@app.post("/api/v1/analyze/contextual")
def contextual(req: ContextualRequest): return {"local": analyze(req.text), "external": GeminiProvider().assess(req.text, req.external_consent)}
@app.post("/api/v1/policy/decision")
def policy_decision(payload: dict):
    score=payload.get('risk_score')
    if not isinstance(score,(int,float)) or not 0 <= score <= 1: raise HTTPException(422,'risk_score must be between 0 and 1')
    return decide(float(score),bool(payload.get('detector_disagreement',False)))
@app.get("/api/v1/policies")
def policies(): return {"policies":[{"policy_id":k,"config":v} for k,v in PROFILES.items()]}

@app.get("/api/v1/projects/{project_id}/policy-versions")
def policy_versions(project_id: str, policy_id: Optional[str] = None):
    conn = db()
    if not workspaces.project(conn, project_id): conn.close(); raise HTTPException(404, "project not found")
    result = policy_lifecycle.list_versions(conn, project_id, policy_id); conn.close(); return {"versions": result}

@app.post("/api/v1/projects/{project_id}/policy-versions", status_code=201)
def create_policy_version(project_id: str, payload: dict):
    conn = db()
    try:
        result = policy_lifecycle.create_draft(conn, project_id, str(payload.get("policy_id", "")), dict(payload.get("config", {})))
        conn.commit(); return result
    except KeyError as exc: raise HTTPException(404, str(exc))
    except (ValueError, TypeError) as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.post("/api/v1/policy-versions/{version_id}/publish")
def publish_policy_version(version_id: str):
    conn = db()
    try: return policy_lifecycle.publish(conn, version_id)
    except KeyError as exc: raise HTTPException(404, str(exc))
    except ValueError as exc: raise HTTPException(409, str(exc))
    finally: conn.close()

@app.post("/api/v1/policy-versions/{version_id}/simulate")
def simulate_policy_version(version_id: str, payload: dict):
    conn = db()
    try: return policy_lifecycle.simulate(conn, version_id, list(payload.get("assessments", [])), str(payload.get("source", "prompt")))
    except KeyError as exc: raise HTTPException(404, str(exc))
    except (ValueError, TypeError) as exc: raise HTTPException(422, str(exc))
    finally: conn.close()
@app.post("/api/v1/policies/{policy_id}/evaluate")
def evaluate_policy_endpoint(policy_id: str, payload: dict):
    try: return evaluate_policy(policy_id,payload,payload.get('source','prompt'))
    except ValueError as exc: raise HTTPException(422,str(exc))
@app.post("/api/v1/rag/demo")
def rag_demo(payload: dict):
    try: return secure_retrieve(str(payload.get('query','')),int(payload.get('top_k',3)),str(payload.get('policy_id','rag_retrieval')))
    except (ValueError,TypeError) as exc: raise HTTPException(422,str(exc))
@app.post("/gateway/v1/inspect")
def gateway(req: GatewayRequest, request: Request):
    started = time.perf_counter()
    if req.batch:
        project_id = auth_project(request, "analyze:batch")
    elif req.retrieved_context is not None:
        project_id = auth_project(request, "analyze:context")
    else:
        project_id = auth_project(request, "analyze:prompt")
    try:
        result = inspect_gateway(req)
        texts = req.batch or [x for x in (req.prompt, req.retrieved_context) if x is not None]
        conn = db(); workspaces.record_usage(conn, project_id, "/gateway/v1/inspect", "completed", (time.perf_counter() - started) * 1000, sum(len(x) for x in texts)); conn.close()
        return {**result, "project_id": project_id}
    except ValueError as exc:
        conn = db(); workspaces.record_usage(conn, project_id, "/gateway/v1/inspect", "failed", (time.perf_counter() - started) * 1000, 0); conn.close(); raise HTTPException(422,str(exc))

@app.get("/api/v1/projects/{project_id}/monitoring")
def project_monitoring(project_id: str, request: Request):
    authorize_project_request(request, project_id, "analytics:read")
    conn = db()
    if not workspaces.project(conn, project_id): conn.close(); raise HTTPException(404, "project not found")
    result = workspaces.usage(conn, project_id); conn.close(); return result

@app.post("/api/v1/projects/{project_id}/playground", status_code=201)
def playground(project_id: str, payload: dict, request: Request):
    authorize_project_request(request, project_id, "scan:run")
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip() or len(text) > 100_000: raise HTTPException(422, "text must be 1-100000 characters")
    policy_id = str(payload.get("policy_id", "general_assistant"))
    conn = db()
    if not workspaces.project(conn, project_id): conn.close(); raise HTTPException(404, "project not found")
    result = analyze(text); result["policy"] = evaluate_policy(policy_id, {**result, "input_length": len(text)}, "prompt")
    session_id = workspaces.save_playground(conn, project_id, policy_id, result); conn.close()
    return {"session_id": session_id, "project_id": project_id, "policy_id": policy_id, "result": result, "raw_input_retained": False}
@app.post("/api/v1/analyze/prompt", response_model=ScanResponse)
def prompt(req: PromptRequest):
    result = analyze(req.text); return {"scan_id": save("prompt", result), "kind": "prompt", "result": result}
@app.post("/api/v1/analyze/batch")
def batch(req: BatchRequest):
    if any(not isinstance(text, str) or not text or len(text) > MAX_BATCH_ITEM_CHARS for text in req.texts):
        raise HTTPException(413, "Each batch item must be non-empty and at most 100000 characters")
    results = [analyze(text) for text in req.texts]
    saved = [{"scan_id": save("batch", item), "result": item} for item in results]
    return {"results": saved, "summary": {"count": len(saved), "risk_levels": {level: sum(x["result"]["risk_level"]==level for x in saved) for level in ("low","moderate","high","critical")}}}
@app.post("/api/v1/analyze/rag-context")
def rag_context(req: RagRequest):
    result = analyze(req.retrieved_context); result["query"] = req.query
    result["pipeline"] = [{"stage":"query","status":"accepted"},{"stage":"retrieval","status":"local_context_received"},{"stage":"security_analysis","status":"complete"},{"stage":"policy_decision","status":"advisory_only"},{"stage":"answer_preparation","status":"blocked_until_downstream_policy" if result["risk_level"] in {"high","critical"} else "review_required"}]
    result["recommendation"] = "Keep retrieved text in a data-only boundary; exclude suspicious passages and require downstream policy review. Reviewed context is not guaranteed safe."
    return {"scan_id": save("rag_context", result), "kind": "rag_context", "result": result}
@app.post("/api/v1/analyze/document")
async def document(file: UploadFile = File(...), chunk_size: int = Query(2000, ge=200, le=10_000)):
    if file.content_type not in {"text/plain", "application/pdf"}: raise HTTPException(415, "Only TXT and PDF uploads are supported")
    data = await file.read(MAX_DOCUMENT_BYTES + 1)
    if len(data) > MAX_DOCUMENT_BYTES: raise HTTPException(413, "Document exceeds 5 MB limit")
    if file.content_type == "application/pdf":
        if not data.startswith(b"%PDF-"): raise HTTPException(415, "PDF signature is invalid")
        try:
            from pypdf import PdfReader
            import io
            reader = PdfReader(io.BytesIO(data))
            if len(reader.pages) > 100: raise HTTPException(413, "PDF exceeds 100 page limit")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc: raise HTTPException(422, f"PDF extraction failed: {type(exc).__name__}")
    else:
        if b"\x00" in data: raise HTTPException(415, "Text file contains binary data")
        text = data.decode("utf-8", errors="replace")
    if not text.strip(): raise HTTPException(422, "Document contains no extractable text")
    chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)] or [""]
    findings = [{"chunk_index": i, "result": analyze(chunk)} for i, chunk in enumerate(chunks)]
    result = {"filename": Path(file.filename or "upload").name, "chunk_size": chunk_size, "extraction_complete": bool(text), "chunks": findings, "retention": "raw content is not persisted by the API"}
    return {"scan_id": save("document", result), "kind": "document", "result": result}
@app.get("/api/v1/scans")
def scans(request: Request):
    conn=db(); identity = getattr(request.state, "identity", None)
    if identity:
        ids = accessible_project_ids(conn, identity["user_id"])
        rows = conn.execute("SELECT id,kind,result,created_at FROM scans WHERE project_id IN (%s) ORDER BY created_at DESC LIMIT 100" % (','.join('?' for _ in ids) or "NULL"), ids).fetchall() if ids else []
    else:
        rows=conn.execute("SELECT id,kind,result,created_at FROM scans ORDER BY created_at DESC LIMIT 100").fetchall()
    conn.close()
    return {"scans": [{"scan_id": r[0], "kind": r[1], "result": json.loads(r[2]), "created_at": r[3]} for r in rows]}
@app.get("/api/v1/scans/{scan_id}")
def scan(scan_id: str, request: Request):
    conn=db(); row=conn.execute("SELECT id,kind,result,created_at FROM scans WHERE id=?", (scan_id,)).fetchone(); conn.close()
    if not row: raise HTTPException(404, "Scan not found")
    if getattr(request.state, "identity", None):
        conn=db(); project_row=conn.execute("SELECT project_id FROM scans WHERE id=?", (scan_id,)).fetchone(); allowed=bool(project_row and project_row[0] in accessible_project_ids(conn, request.state.identity["user_id"])); conn.close()
        if not allowed: raise HTTPException(403, "scan is outside the authenticated organization scope")
    return {"scan_id": row[0], "kind": row[1], "result": json.loads(row[2]), "created_at": row[3]}
@app.get("/api/v1/scans/{scan_id}/report")
def report(scan_id: str, request: Request):
    item=scan(scan_id, request)
    return {"report_title":"LLMGuard AI security report", "scan_id":scan_id, "timestamp":item["created_at"], "source_type":item["kind"], "result":item["result"], "recommended_actions":["Review evidence before allowing downstream actions.","Keep untrusted context in a data-only boundary."], "limitations":"This report contains risk indicators, not proof of an incident."}
@app.delete("/api/v1/scans/{scan_id}", status_code=204)
def delete_scan(scan_id: str, request: Request):
    scan(scan_id, request); conn=db(); reviews.ensure(conn); cur=conn.execute("DELETE FROM scans WHERE id=?", (scan_id,)); conn.execute("DELETE FROM reviews WHERE scan_id=?",(scan_id,)); conn.commit(); conn.close()
    if cur.rowcount == 0: raise HTTPException(404, "Scan not found")
@app.get("/api/v1/dashboard/summary")
def summary(request: Request):
    items=scans(request)["scans"]; levels={x:0 for x in ("low","moderate","high","critical")}
    for item in items: levels[item["result"].get("risk_level", "low")]=levels.get(item["result"].get("risk_level", "low"),0)+1
    return {"scan_count": len(items), "risk_distribution": levels, "synthetic_data": True}
@app.post("/api/v1/scans/{scan_id}/reviews")
def create_review(scan_id:str, payload:dict, request: Request):
    try: scan(scan_id, request)
    except HTTPException: raise
    return reviews.create(scan_id,str(payload.get('notes','')),auth_project(request))
@app.get("/api/v1/reviews")
def list_reviews(request: Request):
    project_id = request.headers.get("X-LLMGuard-Project")
    items = reviews.list_reviews()
    identity = getattr(request.state, "identity", None)
    if identity:
        conn = db(); allowed = set(accessible_project_ids(conn, identity["user_id"])); conn.close()
        items = [item for item in items if item.get("project_id") in allowed]
    return {'reviews':[item for item in items if not project_id or item.get('project_id') == project_id]}
@app.get("/api/v1/reviews/{review_id}")
def get_review(review_id:str, request: Request):
    item=reviews.get(review_id)
    if not item: raise HTTPException(404,'Review not found')
    scan(item['scan_id'], request)
    return item
@app.patch("/api/v1/reviews/{review_id}")
def update_review(review_id:str,payload:dict,request: Request):
    try:
        item=reviews.get(review_id)
        if not item: raise KeyError('review not found')
        scan(item['scan_id'], request)
        return reviews.transition(review_id,str(payload.get('status','')),str(payload.get('notes','')),str(payload.get('rationale','')))
    except KeyError: raise HTTPException(404,'Review not found')
    except ValueError as exc: raise HTTPException(422,str(exc))
@app.get("/api/v1/evaluation")
def evaluation():
    path=Path("models/classical_report.json")
    return json.loads(path.read_text()) if path.exists() else {"status":"unavailable"}

