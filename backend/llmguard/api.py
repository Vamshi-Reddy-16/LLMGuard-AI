"""Small FastAPI application around the offline detector."""
from __future__ import annotations
import json, sqlite3, uuid, os, time, hmac
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, File, HTTPException, UploadFile, Query, Request
from fastapi.responses import JSONResponse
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
from . import reviews, workspaces, policy_lifecycle
from .model_registry import entries as model_registry_entries

DB_PATH = Path("llmguard.sqlite3")
MAX_DOCUMENT_BYTES = 5_000_000
MAX_BATCH_ITEM_CHARS = 100_000
app = FastAPI(title="LLMGuard AI", version="1.0.0", description="Prompt injection risk analysis; detection is not authorization.")
app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("LLMGUARD_FRONTEND_ORIGIN", "http://localhost:5173")], allow_credentials=False, allow_methods=["GET","POST","PATCH","DELETE","OPTIONS"], allow_headers=["*"])

@app.middleware("http")
async def optional_local_api_key(request: Request, call_next):
    """Protect API routes when an authorized non-loopback deployment configures a key."""
    configured = os.getenv("LLMGUARD_API_KEY")
    bearer = request.headers.get("Authorization", "")
    if bearer.startswith("Bearer "):
        conn = db()
        auth = workspaces.authenticate(conn, bearer[7:])
        conn.close()
        if not auth:
            return JSONResponse(status_code=401, content={"detail": "invalid, expired or revoked project credential"})
        request.state.project_auth = auth
    protected = request.url.path.startswith(("/api/", "/gateway/")) and request.url.path != "/api/health"
    if configured and protected and not hmac.compare_digest(request.headers.get("X-LLMGuard-API-Key", ""), configured):
        return JSONResponse(status_code=401, content={"detail": "API authentication required"})
    return await call_next(request)

@app.middleware("http")
async def request_metadata(request: Request, call_next):
    request_id=str(uuid.uuid4()); started=time.perf_counter()
    response=await call_next(request); response.headers["X-Request-ID"]=request_id
    response.headers["X-Process-Time-Ms"]=str(round((time.perf_counter()-started)*1000,3)); return response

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
    return conn
def save(kind: str, result: dict) -> str:
    scan_id = str(uuid.uuid4())
    conn = db(); conn.execute("INSERT INTO scans(id,kind,result) VALUES(?,?,?)", (scan_id, kind, json.dumps(result))); conn.commit(); conn.close()
    return scan_id

@app.get("/api/health")
def health(): return {"status": "ok", "offline_detector": True}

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
def projects():
    conn = db(); result = workspaces.list_projects(conn); conn.close(); return {"projects": result}

@app.post("/api/v1/projects", status_code=201)
def create_project(payload: dict):
    conn = db()
    try:
        result = workspaces.create_project(conn, str(payload.get("name", "")), str(payload.get("description", "")), str(payload.get("category", "general_assistant")), str(payload.get("default_policy", "general_assistant")))
        conn.commit(); return result
    except ValueError as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.get("/api/v1/projects/{project_id}")
def get_project(project_id: str):
    conn = db(); result = workspaces.project(conn, project_id); conn.close()
    if not result: raise HTTPException(404, "project not found")
    return result

@app.get("/api/v1/projects/{project_id}/credentials")
def credentials(project_id: str):
    conn = db()
    if not workspaces.project(conn, project_id): conn.close(); raise HTTPException(404, "project not found")
    result = workspaces.list_keys(conn, project_id); conn.close(); return {"credentials": result}

@app.post("/api/v1/projects/{project_id}/credentials", status_code=201)
def create_credential(project_id: str, payload: dict):
    conn = db()
    try:
        result, token = workspaces.create_key(conn, project_id, str(payload.get("name", "local integration")), list(payload.get("scopes", ["analyze:prompt"])), payload.get("expires_at"))
        conn.commit(); return {"credential": result, "secret": token, "warning": "Store this secret now; it will not be returned again."}
    except KeyError as exc: raise HTTPException(404, str(exc))
    except ValueError as exc: raise HTTPException(422, str(exc))
    finally: conn.close()

@app.delete("/api/v1/projects/{project_id}/credentials/{key_id}", status_code=204)
def revoke_credential(project_id: str, key_id: str):
    conn = db()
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
def project_monitoring(project_id: str):
    conn = db()
    if not workspaces.project(conn, project_id): conn.close(); raise HTTPException(404, "project not found")
    result = workspaces.usage(conn, project_id); conn.close(); return result

@app.post("/api/v1/projects/{project_id}/playground", status_code=201)
def playground(project_id: str, payload: dict):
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
def scans():
    conn=db(); rows=conn.execute("SELECT id,kind,result,created_at FROM scans ORDER BY created_at DESC LIMIT 100").fetchall(); conn.close()
    return {"scans": [{"scan_id": r[0], "kind": r[1], "result": json.loads(r[2]), "created_at": r[3]} for r in rows]}
@app.get("/api/v1/scans/{scan_id}")
def scan(scan_id: str):
    conn=db(); row=conn.execute("SELECT id,kind,result,created_at FROM scans WHERE id=?", (scan_id,)).fetchone(); conn.close()
    if not row: raise HTTPException(404, "Scan not found")
    return {"scan_id": row[0], "kind": row[1], "result": json.loads(row[2]), "created_at": row[3]}
@app.get("/api/v1/scans/{scan_id}/report")
def report(scan_id: str):
    item=scan(scan_id)
    return {"report_title":"LLMGuard AI security report", "scan_id":scan_id, "timestamp":item["created_at"], "source_type":item["kind"], "result":item["result"], "recommended_actions":["Review evidence before allowing downstream actions.","Keep untrusted context in a data-only boundary."], "limitations":"This report contains risk indicators, not proof of an incident."}
@app.delete("/api/v1/scans/{scan_id}", status_code=204)
def delete_scan(scan_id: str):
    conn=db(); reviews.ensure(conn); cur=conn.execute("DELETE FROM scans WHERE id=?", (scan_id,)); conn.execute("DELETE FROM reviews WHERE scan_id=?",(scan_id,)); conn.commit(); conn.close()
    if cur.rowcount == 0: raise HTTPException(404, "Scan not found")
@app.get("/api/v1/dashboard/summary")
def summary():
    items=scans()["scans"]; levels={x:0 for x in ("low","moderate","high","critical")}
    for item in items: levels[item["result"].get("risk_level", "low")]=levels.get(item["result"].get("risk_level", "low"),0)+1
    return {"scan_count": len(items), "risk_distribution": levels, "synthetic_data": True}
@app.post("/api/v1/scans/{scan_id}/reviews")
def create_review(scan_id:str, payload:dict, request: Request):
    try: scan(scan_id)
    except HTTPException: raise
    return reviews.create(scan_id,str(payload.get('notes','')),auth_project(request))
@app.get("/api/v1/reviews")
def list_reviews(request: Request):
    project_id = request.headers.get("X-LLMGuard-Project")
    items = reviews.list_reviews()
    return {'reviews':[item for item in items if not project_id or item.get('project_id') == project_id]}
@app.get("/api/v1/reviews/{review_id}")
def get_review(review_id:str):
    item=reviews.get(review_id)
    if not item: raise HTTPException(404,'Review not found')
    return item
@app.patch("/api/v1/reviews/{review_id}")
def update_review(review_id:str,payload:dict):
    try: return reviews.transition(review_id,str(payload.get('status','')),str(payload.get('notes','')),str(payload.get('rationale','')))
    except KeyError: raise HTTPException(404,'Review not found')
    except ValueError as exc: raise HTTPException(422,str(exc))
@app.get("/api/v1/evaluation")
def evaluation():
    path=Path("models/classical_report.json")
    return json.loads(path.read_text()) if path.exists() else {"status":"unavailable"}

