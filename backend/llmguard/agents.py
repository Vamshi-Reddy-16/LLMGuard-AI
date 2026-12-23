"""Tenant-scoped agent identities and hashed agent credentials."""
from __future__ import annotations
import hashlib, secrets, sqlite3, uuid
from datetime import datetime, timezone

CATEGORIES={"general_assistant","rag_assistant","research_assistant","document_processing","customer_support","coding_assistant","multi_agent_coordinator","custom"}
STATUSES={"active","disabled","archived"}
SCOPES={"agent:invoke","tool:request","context:read","context:write","approval:request"}
def now(): return datetime.now(timezone.utc).isoformat()
def digest(value): return hashlib.sha256(value.encode()).hexdigest()
def ensure(conn):
    conn.execute("CREATE TABLE IF NOT EXISTS agents(agent_id TEXT PRIMARY KEY,organization_id TEXT NOT NULL,project_id TEXT NOT NULL,name TEXT NOT NULL,description TEXT NOT NULL,category TEXT NOT NULL,owner_user_id TEXT NOT NULL,status TEXT NOT NULL,model_provider TEXT,model_identifier TEXT,trust_classification TEXT NOT NULL,policy_profile TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,last_active_at TEXT)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_agents_tenant ON agents(organization_id,project_id,status)")
    conn.execute("CREATE TABLE IF NOT EXISTS agent_credentials(credential_id TEXT PRIMARY KEY,agent_id TEXT NOT NULL,organization_id TEXT NOT NULL,project_id TEXT NOT NULL,name TEXT NOT NULL,secret_hash TEXT NOT NULL UNIQUE,scopes TEXT NOT NULL,created_at TEXT NOT NULL,expires_at TEXT,revoked_at TEXT,last_used_at TEXT)")
def row(item):
    keys=("agent_id","organization_id","project_id","name","description","category","owner_user_id","status","model_provider","model_identifier","trust_classification","policy_profile","created_at","updated_at","last_active_at")
    return dict(zip(keys,item))
def get(conn, agent_id):
    item=conn.execute("SELECT agent_id,organization_id,project_id,name,description,category,owner_user_id,status,model_provider,model_identifier,trust_classification,policy_profile,created_at,updated_at,last_active_at FROM agents WHERE agent_id=?",(agent_id,)).fetchone()
    return row(item) if item else None
def create(conn, org, project, owner, payload):
    name=str(payload.get('name','')).strip(); category=str(payload.get('category','custom'))
    if not name or len(name)>120: raise ValueError('agent name must be 1-120 characters')
    if category not in CATEGORIES: raise ValueError('unsupported agent category')
    stamp=now(); aid=str(uuid.uuid4()); conn.execute("INSERT INTO agents VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(aid,org,project,name,str(payload.get('description',''))[:1000],category,owner,'active',str(payload.get('model_provider','local'))[:80],str(payload.get('model_identifier',''))[:160],str(payload.get('trust_classification','untrusted'))[:40],str(payload.get('policy_profile','general_assistant'))[:80],stamp,stamp,None)); conn.commit(); return get(conn,aid)
def update(conn, agent_id, payload):
    current=get(conn,agent_id)
    if not current: raise KeyError('agent not found')
    allowed={'name','description','category','model_provider','model_identifier','trust_classification','policy_profile','status'}
    values={k:payload[k] for k in allowed if k in payload}
    if 'category' in values and values['category'] not in CATEGORIES: raise ValueError('unsupported agent category')
    if 'status' in values and values['status'] not in STATUSES: raise ValueError('unsupported agent status')
    if not values:return current
    assignments=','.join(f'{k}=?' for k in values); conn.execute(f"UPDATE agents SET {assignments},updated_at=? WHERE agent_id=?",[*values.values(),now(),agent_id]);conn.commit();return get(conn,agent_id)
def list_agents(conn, project_ids):
    if not project_ids:return []
    marks=','.join('?'*len(project_ids)); return [row(x) for x in conn.execute(f"SELECT agent_id,organization_id,project_id,name,description,category,owner_user_id,status,model_provider,model_identifier,trust_classification,policy_profile,created_at,updated_at,last_active_at FROM agents WHERE project_id IN ({marks}) ORDER BY created_at DESC",project_ids)]
def credential(conn, agent, name, scopes, expires_at):
    if not set(scopes).issubset(SCOPES): raise ValueError('unsupported agent credential scope')
    secret='lga_'+secrets.token_urlsafe(32); cid=str(uuid.uuid4()); conn.execute("INSERT INTO agent_credentials VALUES(?,?,?,?,?,?,?,?,?,?,?)",(cid,agent['agent_id'],agent['organization_id'],agent['project_id'],name,digest(secret),','.join(sorted(set(scopes))),now(),expires_at,None,None));conn.commit();return {'credential_id':cid,'agent_id':agent['agent_id'],'name':name,'scopes':sorted(set(scopes)),'expires_at':expires_at},secret
def authenticate(conn, secret):
    item=conn.execute("SELECT credential_id,agent_id,organization_id,project_id,scopes,expires_at,revoked_at FROM agent_credentials WHERE secret_hash=?",(digest(secret),)).fetchone()
    if not item or item[6] or (item[5] and item[5] < now()): return None
    agent=get(conn,item[1]);
    if not agent or agent['status']!='active': return None
    conn.execute("UPDATE agent_credentials SET last_used_at=? WHERE credential_id=?",(now(),item[0]));conn.commit()
    return {'credential_id':item[0],'agent_id':item[1],'organization_id':item[2],'project_id':item[3],'scopes':set(item[4].split(','))}
