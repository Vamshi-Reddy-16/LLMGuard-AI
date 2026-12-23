"""Transactional, single-use human approval records."""
from __future__ import annotations
import sqlite3,uuid
from datetime import datetime,timezone,timedelta
from .tool_firewall import sha
STATES={'pending','approved','rejected','expired','cancelled','consumed'}
def now():return datetime.now(timezone.utc).isoformat()
def ensure(conn):
    conn.execute('CREATE TABLE IF NOT EXISTS approvals(approval_id TEXT PRIMARY KEY,organization_id TEXT NOT NULL,project_id TEXT NOT NULL,agent_id TEXT NOT NULL,decision_id TEXT NOT NULL,invocation_hash TEXT NOT NULL,policy_version TEXT NOT NULL,risk_classification TEXT NOT NULL,action_summary TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,expires_at TEXT NOT NULL,assigned_reviewer TEXT,reviewer_rationale TEXT,consumed_at TEXT)');conn.execute('CREATE INDEX IF NOT EXISTS idx_approvals_tenant ON approvals(organization_id,project_id,status)');conn.commit()
def create(conn,org,project,agent,decision,summary,ttl_minutes=15):
    aid=str(uuid.uuid4());stamp=datetime.now(timezone.utc);expires=(stamp+timedelta(minutes=max(1,min(ttl_minutes,1440)))).isoformat();conn.execute('INSERT INTO approvals VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(aid,org,project,agent,decision['decision_id'],decision['argument_hash'],decision.get('policy_version','default'),decision.get('risk_classification','unknown'),summary[:500],'pending',stamp.isoformat(),expires,None,None,None));conn.commit();return get(conn,aid)
def get(conn,aid):
    row=conn.execute('SELECT approval_id,organization_id,project_id,agent_id,decision_id,invocation_hash,policy_version,risk_classification,action_summary,status,created_at,expires_at,assigned_reviewer,reviewer_rationale,consumed_at FROM approvals WHERE approval_id=?',(aid,)).fetchone();return dict(zip(('approval_id','organization_id','project_id','agent_id','decision_id','invocation_hash','policy_version','risk_classification','action_summary','status','created_at','expires_at','assigned_reviewer','reviewer_rationale','consumed_at'),row)) if row else None
def transition(conn,aid,status,reviewer,rationale=''):
    item=get(conn,aid)
    if not item:raise KeyError('approval not found')
    if item['status']!='pending':raise ValueError('approval is no longer pending')
    if item['expires_at']<now():conn.execute("UPDATE approvals SET status='expired' WHERE approval_id=?",(aid,));conn.commit();raise ValueError('approval expired')
    if status not in {'approved','rejected','cancelled'}:raise ValueError('invalid approval state')
    conn.execute('UPDATE approvals SET status=?,assigned_reviewer=?,reviewer_rationale=? WHERE approval_id=? AND status=?',(status,reviewer,rationale[:1000],aid,'pending'));conn.commit();return get(conn,aid)
def consume(conn,aid,agent_id,args):
    item=get(conn,aid)
    if not item:raise KeyError('approval not found')
    if item['status']!='approved':raise ValueError('approval is not approved')
    if item['agent_id']!=agent_id or item['invocation_hash']!=sha(args):raise ValueError('approval does not match invocation')
    cur=conn.execute("UPDATE approvals SET status='consumed',consumed_at=? WHERE approval_id=? AND status='approved'",(now(),aid));conn.commit()
    if cur.rowcount!=1:raise ValueError('approval already consumed')
    return get(conn,aid)
