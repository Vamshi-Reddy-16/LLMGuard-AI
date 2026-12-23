import sqlite3
from llmguard import agents

def test_agent_credentials_are_scoped_and_hashed():
    conn=sqlite3.connect(':memory:'); agents.ensure(conn)
    item=agents.create(conn,'org-a','project-a','user-a',{'name':'Research','category':'research_assistant'})
    cred,secret=agents.credential(conn,item,'demo',['agent:invoke','tool:request'],None)
    assert secret.startswith('lga_') and secret not in conn.execute('SELECT secret_hash FROM agent_credentials').fetchone()[0]
    assert agents.authenticate(conn,secret)['agent_id']==item['agent_id']
    assert agents.authenticate(conn,'lga-invalid') is None
    agents.update(conn,item['agent_id'],{'status':'disabled'})
    assert agents.authenticate(conn,secret) is None
