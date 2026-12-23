import sqlite3
from llmguard.tool_firewall import ToolFirewall

def test_firewall_denies_unknown_and_validates_arguments():
    conn=sqlite3.connect(':memory:'); fw=ToolFirewall(conn); fw.ensure()
    fw.register({'tool_id':'calc','organization_id':'o1','project_id':'p1','name':'Calculator','required_scope':'tool:request','input_schema':{'type':'object','properties':{'a':{'type':'number','minimum':0,'maximum':10}},'required':['a']},'side_effect':'none'},lambda x:{'value':x['a']*2})
    agent={'agent_id':'a1','organization_id':'o1','project_id':'p1','scopes':{'tool:request'}}
    assert fw.decide(agent,'missing',{})['decision']=='DENY'
    bad=fw.decide(agent,'calc',{'a':99}); assert bad['decision']=='INVALID_REQUEST'
    good=fw.decide(agent,'calc',{'a':2}); assert good['decision']=='ALLOW'; assert fw.execute(good,agent,'calc',{'a':2})['status']=='executed'
    assert fw.execute(good,agent,'calc',{'a':3})['status']=='denied'

def test_firewall_requires_approval_for_side_effects():
    conn=sqlite3.connect(':memory:'); fw=ToolFirewall(conn); fw.ensure(); fw.register({'tool_id':'ticket','organization_id':'o1','project_id':'p1','name':'Ticket','required_scope':'tool:request','side_effect':'side_effect'})
    result=fw.decide({'agent_id':'a','organization_id':'o1','project_id':'p1','scopes':{'tool:request'}},'ticket',{})
    assert result['decision']=='REQUIRE_APPROVAL'
