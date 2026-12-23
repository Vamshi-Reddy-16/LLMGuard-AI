"""Deterministic authorization and safe local tool execution."""
from __future__ import annotations
import hashlib, json, sqlite3, time, uuid
from datetime import datetime, timezone
from typing import Callable

DECISIONS={'ALLOW','DENY','REQUIRE_APPROVAL','REQUIRE_MANUAL_REVIEW','INVALID_REQUEST'}
def now(): return datetime.now(timezone.utc).isoformat()
def sha(value): return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def depth(value,level=0):
    if level>20:return level
    if isinstance(value,dict): return max([level]+[depth(v,level+1) for v in value.values()])
    if isinstance(value,list): return max([level]+[depth(v,level+1) for v in value])
    return level
def validate(schema,args):
    findings=[]
    if not isinstance(args,dict): return ['arguments must be a JSON object']
    if len(json.dumps(args))>100_000 or depth(args)>8:return ['arguments exceed size or nesting limits']
    props=schema.get('properties',{}); required=set(schema.get('required',[])); unknown=set(args)-set(props)
    if unknown:return [f'unexpected argument: {x}' for x in sorted(unknown)]
    for key in required-set(args): findings.append(f'missing required argument: {key}')
    for key,val in args.items():
        spec=props.get(key,{})
        if spec.get('type')=='string' and (not isinstance(val,str) or len(val)>int(spec.get('maxLength',10000))): findings.append(f'invalid string argument: {key}')
        if spec.get('type')=='number' and (not isinstance(val,(int,float)) or val<spec.get('minimum',-1e100) or val>spec.get('maximum',1e100)): findings.append(f'invalid numeric argument: {key}')
        if spec.get('type')=='integer' and (not isinstance(val,int) or val<spec.get('minimum',-1e100) or val>spec.get('maximum',1e100)): findings.append(f'invalid integer argument: {key}')
        if spec.get('type')=='boolean' and not isinstance(val,bool): findings.append(f'invalid boolean argument: {key}')
    return findings

class ToolFirewall:
    def __init__(self,conn:sqlite3.Connection): self.conn=conn; self.handlers:dict[str,Callable]= {}
    def ensure(self):
        self.conn.execute("CREATE TABLE IF NOT EXISTS tools(tool_id TEXT PRIMARY KEY,organization_id TEXT NOT NULL,project_id TEXT NOT NULL,name TEXT NOT NULL,description TEXT NOT NULL,version TEXT NOT NULL,input_schema TEXT NOT NULL,output_schema TEXT NOT NULL,required_scope TEXT NOT NULL,risk_classification TEXT NOT NULL,side_effect TEXT NOT NULL,approval_required INTEGER NOT NULL,timeout_ms INTEGER NOT NULL,enabled INTEGER NOT NULL,created_at TEXT NOT NULL)")
        self.conn.execute("CREATE TABLE IF NOT EXISTS tool_decisions(decision_id TEXT PRIMARY KEY,request_id TEXT NOT NULL,organization_id TEXT,project_id TEXT,agent_id TEXT,tool_id TEXT NOT NULL,decision TEXT NOT NULL,policy_version TEXT,argument_hash TEXT,findings TEXT NOT NULL,explanation TEXT NOT NULL,created_at TEXT NOT NULL)");self.conn.commit()
    def register(self,definition,handler=None):
        if not definition.get('tool_id') or not definition.get('organization_id') or not definition.get('project_id'): raise ValueError('tool ownership is required')
        self.conn.execute("INSERT OR REPLACE INTO tools VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(definition['tool_id'],definition['organization_id'],definition['project_id'],definition['name'],definition.get('description','')[:1000],definition.get('version','1'),json.dumps(definition.get('input_schema',{'type':'object','properties':{}})),json.dumps(definition.get('output_schema',{})),definition.get('required_scope','tool:request'),definition.get('risk_classification','low'),definition.get('side_effect','none'),int(bool(definition.get('approval_required',False))),int(definition.get('timeout_ms',3000)),int(bool(definition.get('enabled',True))),now()));self.conn.commit()
        if handler:self.handlers[definition['tool_id']]=handler
    def decide(self,agent,tool_id,args,policy_version='default',detector_findings=None):
        request_id=str(uuid.uuid4()); decision_id=str(uuid.uuid4()); tool=self.conn.execute('SELECT * FROM tools WHERE tool_id=?',(tool_id,)).fetchone(); findings=[]
        if not tool: decision='DENY'; explanation='unknown tool is denied'
        elif not agent or agent.get('agent_id') is None: decision='DENY'; explanation='agent identity is required'
        elif agent.get('project_id')!=tool[2] or agent.get('organization_id')!=tool[1]: decision='DENY'; explanation='agent and tool tenant do not match'
        elif tool[13]!=1: decision='DENY'; explanation='tool is disabled'
        elif tool[8] not in agent.get('scopes',set()): decision='DENY'; explanation='agent credential lacks required tool scope'
        else:
            findings=validate(json.loads(tool[6]),args)
            if findings: decision='INVALID_REQUEST'; explanation='tool arguments failed strict schema validation'
            elif tool[11] or tool[10] in {'side_effect','high'}: decision='REQUIRE_APPROVAL'; explanation='registered tool requires human approval'
            else: decision='ALLOW'; explanation='identity, tenant, scope and argument checks passed'
        self.conn.execute('INSERT INTO tool_decisions VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(decision_id,request_id,agent.get('organization_id') if agent else None,agent.get('project_id') if agent else None,agent.get('agent_id') if agent else None,tool_id,decision,policy_version,sha(args),json.dumps(findings),explanation,now()));self.conn.commit()
        return {'decision_id':decision_id,'request_id':request_id,'decision':decision,'policy_version':policy_version,'argument_validation_findings':findings,'detector_findings':detector_findings or [],'explanation':explanation,'timestamp':now(),'argument_hash':sha(args)}
    def execute(self,decision,agent,tool_id,args):
        if decision['decision']!='ALLOW':return {'status':'not_executed','decision':decision['decision']}
        if decision.get('argument_hash')!=sha(args):return {'status':'denied','reason':'arguments changed after decision'}
        handler=self.handlers.get(tool_id)
        if not handler:return {'status':'denied','reason':'no registered local execution adapter'}
        started=time.perf_counter(); result=handler(args); return {'status':'executed','result':result,'duration_ms':round((time.perf_counter()-started)*1000,3)}
