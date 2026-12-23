import sqlite3
import pytest
from llmguard.approvals import ensure,create,transition,consume
from llmguard.tool_firewall import sha
def test_approval_is_bound_and_single_use():
    conn=sqlite3.connect(':memory:');ensure(conn);d={'decision_id':'d1','argument_hash':sha({'x':1}),'policy_version':'v1','risk_classification':'high'};item=create(conn,'o','p','a',d,'mock action');assert transition(conn,item['approval_id'],'approved','reviewer')['status']=='approved';assert consume(conn,item['approval_id'],'a',{'x':1})['status']=='consumed'
    with pytest.raises(ValueError):consume(conn,item['approval_id'],'a',{'x':1})
