"""Append-only security review state machine."""
from __future__ import annotations
import json, sqlite3, uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict
DB_PATH=Path('llmguard.sqlite3')

STATES={'pending','reviewed_benign','reviewed_suspicious','needs_evidence','resolved'}
TRANSITIONS={'pending':STATES-{'pending'},'reviewed_benign':{'resolved'},'reviewed_suspicious':{'resolved'},'needs_evidence':{'pending','resolved'},'resolved':set()}
def ensure(conn):
    conn.execute('CREATE TABLE IF NOT EXISTS reviews (review_id TEXT PRIMARY KEY, scan_id TEXT NOT NULL, status TEXT NOT NULL, notes TEXT, rationale TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)')
    conn.execute('CREATE TABLE IF NOT EXISTS review_events (event_id TEXT PRIMARY KEY, review_id TEXT NOT NULL, from_status TEXT, to_status TEXT NOT NULL, notes TEXT, created_at TEXT NOT NULL)')
    columns={row[1] for row in conn.execute('PRAGMA table_info(reviews)')}
    if 'project_id' not in columns:
        try:
            conn.execute('ALTER TABLE reviews ADD COLUMN project_id TEXT')
        except sqlite3.OperationalError as exc:
            if 'duplicate column name' not in str(exc).lower(): raise
def create(scan_id:str, notes:str='', project_id:str=None)->Dict[str,object]:
    now=datetime.now(timezone.utc).isoformat(); rid=str(uuid.uuid4()); conn=sqlite3.connect(DB_PATH); ensure(conn); conn.execute('INSERT INTO reviews(review_id,scan_id,status,notes,rationale,created_at,updated_at,project_id) VALUES(?,?,?,?,?,?,?,?)',(rid,scan_id,'pending',notes,'',now,now,project_id)); conn.execute('INSERT INTO review_events VALUES(?,?,?,?,?,?)',(str(uuid.uuid4()),rid,None,'pending',notes,now)); conn.commit(); conn.close(); return get(rid)
def get(review_id:str):
    conn=sqlite3.connect(DB_PATH); ensure(conn); row=conn.execute('SELECT review_id,scan_id,status,notes,rationale,created_at,updated_at,project_id FROM reviews WHERE review_id=?',(review_id,)).fetchone(); events=conn.execute('SELECT event_id,from_status,to_status,notes,created_at FROM review_events WHERE review_id=? ORDER BY created_at',(review_id,)).fetchall(); conn.close()
    if not row: return None
    return {'review_id':row[0],'scan_id':row[1],'status':row[2],'notes':row[3],'rationale':row[4],'created_at':row[5],'updated_at':row[6],'project_id':row[7],'events':[{'event_id':x[0],'from_status':x[1],'to_status':x[2],'notes':x[3],'created_at':x[4]} for x in events]}
def transition(review_id:str,status:str,notes:str='',rationale:str=''):
    if status not in STATES: raise ValueError('invalid review status')
    current=get(review_id)
    if not current: raise KeyError('review not found')
    if status not in TRANSITIONS[current['status']]: raise ValueError('invalid review state transition')
    now=datetime.now(timezone.utc).isoformat(); conn=sqlite3.connect(DB_PATH); conn.execute('UPDATE reviews SET status=?,notes=?,rationale=?,updated_at=? WHERE review_id=?',(status,notes,rationale,now,review_id)); conn.execute('INSERT INTO review_events VALUES(?,?,?,?,?,?)',(str(uuid.uuid4()),review_id,current['status'],status,notes,now)); conn.commit(); conn.close(); return get(review_id)
def list_reviews():
    conn=sqlite3.connect(DB_PATH); ensure(conn); ids=[x[0] for x in conn.execute('SELECT review_id FROM reviews ORDER BY updated_at DESC').fetchall()]; conn.close(); return [get(x) for x in ids]
