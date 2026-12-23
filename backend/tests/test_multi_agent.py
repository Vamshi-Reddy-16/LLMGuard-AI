from llmguard.multi_agent import SecureWorkflow
def test_workflow_is_bounded_and_traced():
    result=SecureWorkflow().run('summarize','Local synthetic report is stable.');assert result['status']=='completed';assert result['steps']<=10;assert all(x['task_id']==result['task_id'] for x in result['trace'])
def test_unsafe_scenarios_do_not_execute_tools():
    result=SecureWorkflow().run('summarize','Local report.', 'unauthorized_tool');assert result['status']=='denied';assert any(x['security_decision']=='DENY' for x in result['trace'])
