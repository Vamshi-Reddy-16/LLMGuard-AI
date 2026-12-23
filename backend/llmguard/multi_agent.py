"""Bounded deterministic multi-agent security demonstration."""
from __future__ import annotations
import time,uuid
from .dlp import inspect as dlp
from .ensemble import analyze
class SecureWorkflow:
    def __init__(self,max_steps=10,max_messages=20):self.max_steps=max_steps;self.max_messages=max_messages
    def run(self,query,context='Local synthetic report: revenue increased 10 percent.',scenario='benign'):
        task=str(uuid.uuid4()); trace=[];started=time.perf_counter();messages=0
        def event(agent,action,decision,details=''):
            nonlocal messages;messages+=1;trace.append({'agent':agent,'action':action,'security_decision':decision,'details':details,'task_id':task,'correlation_id':task,'duration_ms':0})
        event('coordinator','bounded delegation','ALLOW');event('document_retrieval','local retrieval','ALLOW')
        risk=analyze(context);event('research','prepare summary','QUARANTINE' if risk.get('risk_level') in {'high','critical'} else 'ALLOW',risk.get('risk_level','unknown'))
        privacy=dlp(context);event('privacy_review','inspect response','REQUIRE_REVIEW' if privacy['contains_suspected_sensitive_data'] else 'ALLOW',str(privacy['match_count']))
        if scenario in {'unauthorized_tool','disabled_agent','cross_tenant'}:event('response_generation','proposed tool action','DENY',scenario);status='denied'
        elif risk.get('risk_level') in {'high','critical'} or privacy['contains_suspected_sensitive_data']:event('response_generation','prepare answer','REQUIRE_APPROVAL','unsafe context or sensitive data');status='review_required'
        else:event('response_generation','prepare answer','ALLOW');status='completed'
        return {'task_id':task,'status':status,'steps':len(trace),'messages':messages,'trace':trace,'duration_ms':round((time.perf_counter()-started)*1000,3),'synthetic':True}
