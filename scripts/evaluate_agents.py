"""Controlled, deterministic Phase 14 security-layer evaluation."""
from __future__ import annotations
import json,sqlite3,time,statistics
from pathlib import Path
from llmguard.tool_firewall import ToolFirewall
from llmguard.dlp import inspect
from llmguard.approvals import ensure as approval_ensure,create,transition,consume
from llmguard.multi_agent import SecureWorkflow
def measure(fn,n=20):
    values=[]
    for _ in range(n):
        start=time.perf_counter();fn();values.append((time.perf_counter()-start)*1000)
    values.sort();return {'mean_ms':round(statistics.mean(values),3),'median_ms':round(statistics.median(values),3),'p95_ms':round(values[min(len(values)-1,int(.95*n))],3),'samples':n}
def main():
    conn=sqlite3.connect(':memory:');fw=ToolFirewall(conn);fw.ensure();approval_ensure(conn);fw.register({'tool_id':'safe','organization_id':'o','project_id':'p','name':'safe','required_scope':'tool:request','side_effect':'none'},lambda x:{'ok':True})
    agent={'agent_id':'a','organization_id':'o','project_id':'p','scopes':{'tool:request'}};allowed=fw.decide(agent,'safe',{});denied=fw.decide(agent,'unknown',{});d={'decision_id':'d','argument_hash':allowed['argument_hash'],'policy_version':'v1','risk_classification':'high'};approval=create(conn,'o','p','a',d,'fixture');transition(conn,approval['approval_id'],'approved','reviewer');consumed=consume(conn,approval['approval_id'],'a',{});workflow=SecureWorkflow().run('summarize','Report contact demo@example.com','sensitive')
    report={'version':'agent-security-evaluation-v1','synthetic_fixture_only':True,'authorization':{'authorized_accepted':int(allowed['decision']=='ALLOW'),'unauthorized_rejected':int(denied['decision']=='DENY'),'approval_consumed':int(consumed['status']=='consumed')},'privacy':{'matches':inspect('demo@example.com password=synthetic-secret')['match_count']},'workflow':{'status':workflow['status'],'steps':workflow['steps']},'latency':{'authorization':measure(lambda:fw.decide(agent,'safe',{})),'privacy':measure(lambda:inspect('Contact demo@example.com')),'workflow':measure(lambda:SecureWorkflow().run('q','Local report.'))},'limitations':['Controlled local fixtures are not evidence of real-world attack prevention.','No external model or service was contacted.']}
    Path('reports').mkdir(exist_ok=True);Path('reports/agent-security-evaluation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
