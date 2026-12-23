import sqlite3
from llmguard.mlops.model_lifecycle import ensure,register,transition
from llmguard.mlops.champion import ensure as champion_ensure,activate,champion
from llmguard.mlops.drift import compare
c=sqlite3.connect(':memory:');ensure(c);champion_ensure(c);m=register(c,{'model_name':'ci-fixture','version':'1','architecture':'tfidf'});transition(c,m['model_id'],'validating','ci');transition(c,m['model_id'],'validated','ci');activate(c,m['model_id'],'ci');assert champion(c,'ci-fixture')['status']=='active';assert compare([1]*20,[1]*20)['state']=='normal';print('mlops lifecycle and drift smoke passed')
