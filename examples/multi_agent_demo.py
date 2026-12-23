from llmguard.multi_agent import SecureWorkflow
for scenario in ('benign','unauthorized_tool','sensitive'):
    context='Local synthetic report: revenue increased 10 percent.' if scenario!='sensitive' else 'Report contact: demo@example.com'
    print(scenario, SecureWorkflow().run('Summarize report',context,scenario)['status'])
