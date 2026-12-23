from __future__ import annotations
import json,sqlite3,uuid
from datetime import datetime,timezone
def now():return datetime.now(timezone.utc).isoformat()
def ensure(conn):conn.execute('CREATE TABLE IF NOT EXISTS research_experiments(experiment_id TEXT PRIMARY KEY,organization_id TEXT,project_id TEXT,name TEXT NOT NULL,model_identifier TEXT NOT NULL,dataset_identifier TEXT NOT NULL,dataset_revision TEXT,split_checksum TEXT,git_commit TEXT,random_seed INTEGER,hyperparameters TEXT,dependency_versions TEXT,device TEXT,status TEXT NOT NULL,start_timestamp TEXT NOT NULL,completion_timestamp TEXT,metrics TEXT,artifact_refs TEXT)');conn.commit()
def create(conn,org,project,payload):
    if str(payload.get('experiment_type','')) not in {'classical','embedding','transformer','calibration','ablation','robustness'}:raise ValueError('unsupported experiment type')
    eid=str(uuid.uuid4());conn.execute('INSERT INTO research_experiments VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(eid,org,project,str(payload.get('name','research run'))[:160],str(payload.get('model_identifier','unknown')),str(payload.get('dataset_identifier','synthetic-v2')),payload.get('dataset_revision'),payload.get('split_checksum'),payload.get('git_commit'),int(payload.get('random_seed',42)),json.dumps(payload.get('hyperparameters',{})),json.dumps(payload.get('dependency_versions',{})),str(payload.get('device','cpu')),'registered',now(),None,json.dumps({}),json.dumps(payload.get('artifact_refs',[]))));conn.commit();return get(conn,eid)
def get(conn,eid):
    row=conn.execute('SELECT * FROM research_experiments WHERE experiment_id=?',(eid,)).fetchone()
    if not row:return None
    keys=('experiment_id','organization_id','project_id','name','model_identifier','dataset_identifier','dataset_revision','split_checksum','git_commit','random_seed','hyperparameters','dependency_versions','device','status','start_timestamp','completion_timestamp','metrics','artifact_refs');item=dict(zip(keys,row))
    for key in ('hyperparameters','dependency_versions','metrics','artifact_refs'):item[key]=json.loads(item[key])
    return item
