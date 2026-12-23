import sqlite3,pytest
from llmguard.mlops.model_lifecycle import ensure,register,transition,validate
def test_model_lifecycle_requires_explicit_transitions():
    c=sqlite3.connect(':memory:');ensure(c);m=register(c,{'model_name':'fixture','architecture':'tfidf'});assert m['status']=='candidate';result=validate(c,m['model_id'],{'macro_f1':.8,'false_positive_rate':.1,'false_negative_rate':.1},{'min_macro_f1':.7,'max_false_positive_rate':.2,'max_false_negative_rate':.2});assert result['passed'];transition(c,m['model_id'],'validated','reviewer');transition(c,m['model_id'],'active','admin');assert transition(c,m['model_id'],'archived','admin')['status']=='archived'
def test_model_lifecycle_rejects_invalid_transition():
    c=sqlite3.connect(':memory:');ensure(c);m=register(c,{});
    with pytest.raises(ValueError):transition(c,m['model_id'],'active','admin')
