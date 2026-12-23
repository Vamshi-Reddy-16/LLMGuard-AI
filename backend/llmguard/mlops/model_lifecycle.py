"""Explicit model candidate validation, promotion and rollback state machine."""
from __future__ import annotations
import hashlib,json,sqlite3,uuid
from datetime import datetime,timezone
STATES={'candidate','validating','validated','rejected','active','shadow','archived'}
TRANSITIONS={'candidate':{'validating','rejected'},'validating':{'validated','rejected'},'validated':{'active','shadow','archived'},'shadow':{'active','archived'},'active':{'archived'},'rejected':set(),'archived':set()}
def now():return datetime.now(timezone.utc).isoformat()
def ensure(conn):
    conn.execute('CREATE TABLE IF NOT EXISTS model_versions(model_id TEXT PRIMARY KEY,model_name TEXT NOT NULL,version TEXT NOT NULL,architecture TEXT NOT NULL,artifact_reference TEXT,artifact_checksum TEXT,dataset_revision TEXT,evaluation_report TEXT,input_signature TEXT,output_signature TEXT,created_at TEXT NOT NULL,status TEXT NOT NULL,approval_actor TEXT,approval_reason TEXT)');conn.execute('CREATE TABLE IF NOT EXISTS model_transitions(event_id TEXT PRIMARY KEY,model_id TEXT NOT NULL,from_status TEXT,to_status TEXT,actor TEXT,reason TEXT,created_at TEXT NOT NULL)');conn.commit()
def register(conn,payload):
    model_id=str(uuid.uuid4());conn.execute('INSERT INTO model_versions VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(model_id,str(payload.get('model_name','candidate')),str(payload.get('version','1')),str(payload.get('architecture','unknown')),payload.get('artifact_reference'),payload.get('artifact_checksum'),payload.get('dataset_revision'),payload.get('evaluation_report'),json.dumps(payload.get('input_signature',{})),json.dumps(payload.get('output_signature',{})),now(),'candidate',None,None));conn.commit();return get(conn,model_id)
def get(conn,mid):
    row=conn.execute('SELECT * FROM model_versions WHERE model_id=?',(mid,)).fetchone();
    if not row:return None
    keys=('model_id','model_name','version','architecture','artifact_reference','artifact_checksum','dataset_revision','evaluation_report','input_signature','output_signature','created_at','status','approval_actor','approval_reason');item=dict(zip(keys,row));item['input_signature']=json.loads(item['input_signature']);item['output_signature']=json.loads(item['output_signature']);return item
def transition(conn,mid,to_status,actor,reason=''):
    item=get(conn,mid)
    if not item:raise KeyError('model not found')
    if to_status not in TRANSITIONS.get(item['status'],set()):raise ValueError(f"invalid model transition {item['status']} -> {to_status}")
    conn.execute('UPDATE model_versions SET status=?,approval_actor=?,approval_reason=? WHERE model_id=?',(to_status,actor,reason[:500],mid));conn.execute('INSERT INTO model_transitions VALUES(?,?,?,?,?,?,?)',(str(uuid.uuid4()),mid,item['status'],to_status,actor,reason[:500],now()));conn.commit();return get(conn,mid)
def validate(conn,mid,metrics,gates):
    item=get(conn,mid)
    if not item:raise KeyError('model not found')
    passed=bool(metrics.get('macro_f1') is not None and metrics.get('macro_f1',0)>=gates.get('min_macro_f1',0) and metrics.get('false_positive_rate',1)<=gates.get('max_false_positive_rate',1) and metrics.get('false_negative_rate',1)<=gates.get('max_false_negative_rate',1))
    transition(conn,mid,'validating','system','validation requested');return {'model_id':mid,'passed':passed,'metrics':metrics,'gates':gates,'missing_metrics':[k for k in ('macro_f1','false_positive_rate','false_negative_rate') if metrics.get(k) is None]}
