import sqlite3,pytest
from llmguard.mlops.model_lifecycle import ensure,register,transition
from llmguard.mlops.champion import ensure as champion_ensure,activate,champion,rollback
def test_champion_activation_and_rollback():
    c=sqlite3.connect(':memory:');ensure(c);champion_ensure(c);a=register(c,{'model_name':'fixture','version':'1'});b=register(c,{'model_name':'fixture','version':'2'});transition(c,a['model_id'],'validating','system');transition(c,a['model_id'],'validated','system');activate(c,a['model_id'],'admin');transition(c,b['model_id'],'validating','system');transition(c,b['model_id'],'validated','system');activate(c,b['model_id'],'admin');assert champion(c,'fixture')['model_id']==b['model_id']
    # archived former champion cannot be activated without explicit revalidation
    with pytest.raises(ValueError):rollback(c,'fixture',a['model_id'],'admin','test rollback')
