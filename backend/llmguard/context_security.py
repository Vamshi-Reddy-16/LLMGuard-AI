"""Provenance-aware agent context and memory controls."""
from __future__ import annotations
import hashlib,sqlite3,uuid
from datetime import datetime,timezone
from .ensemble import analyze
from .dlp import inspect as inspect_sensitive
STATES={'proposed','approved','quarantined','expired','removed'}
def now():return datetime.now(timezone.utc).isoformat()
def digest(text):return hashlib.sha256(text.encode()).hexdigest()
def ensure(conn):
    conn.execute('CREATE TABLE IF NOT EXISTS context_records(context_id TEXT PRIMARY KEY,organization_id TEXT NOT NULL,project_id TEXT NOT NULL,agent_id TEXT,source_category TEXT NOT NULL,source_reference TEXT NOT NULL,content_hash TEXT NOT NULL,trust_metadata TEXT NOT NULL,inspection_status TEXT NOT NULL,created_at TEXT NOT NULL,expires_at TEXT,raw_content TEXT)');conn.execute('CREATE INDEX IF NOT EXISTS idx_context_tenant ON context_records(organization_id,project_id,inspection_status)');conn.commit()
def propose(conn,org,project,agent,source,reference,text,retain=False,expires_at=None):
    if not text or len(text)>100_000:raise ValueError('context must be 1-100000 characters')
    context_id=str(uuid.uuid4()); local=analyze(text); privacy=inspect_sensitive(text); status='quarantined' if local.get('risk_level') in {'high','critical'} or privacy['contains_suspected_sensitive_data'] else 'proposed'
    conn.execute('INSERT INTO context_records VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(context_id,org,project,agent,source,reference,digest(text),'untrusted','inspected',now(),expires_at,text if retain else None));conn.commit()
    return {'context_id':context_id,'status':status,'source_category':source,'content_hash':digest(text),'risk_level':local.get('risk_level'),'privacy_match_count':privacy['match_count'],'recommendation':'exclude or review before treating as context' if status=='quarantined' else 'keep as data-only context'}
def list_records(conn,project_ids):
    if not project_ids:return []
    marks=','.join('?'*len(project_ids));rows=conn.execute(f'SELECT context_id,organization_id,project_id,agent_id,source_category,source_reference,content_hash,trust_metadata,inspection_status,created_at,expires_at FROM context_records WHERE project_id IN ({marks}) ORDER BY created_at DESC',project_ids);keys=('context_id','organization_id','project_id','agent_id','source_category','source_reference','content_hash','trust_metadata','inspection_status','created_at','expires_at');return [dict(zip(keys,row)) for row in rows]
