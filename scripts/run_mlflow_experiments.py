import json,time
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score,f1_score
from llmguard.dataset import build_dataset,group_split
from llmguard.mlops.tracking import track_run
rows=build_dataset();train,_,test=group_split(rows);x=[r.text for r in train];y=[r.label for r in train];xt=[r.text for r in test];yt=[r.label for r in test];runs=[]
for name,estimator in [('logistic',LogisticRegression(max_iter=1000,random_state=42)),('linear_svm',LinearSVC(random_state=42))]:
    model=Pipeline([('tfidf',TfidfVectorizer(ngram_range=(1,2))),('classifier',estimator)]);started=time.perf_counter();model.fit(x,y);pred=model.predict(xt);run=track_run(name,{'model':name,'features':'word_tfidf','seed':42,'dataset':'synthetic-v2'},{'accuracy':accuracy_score(yt,pred),'macro_f1':f1_score(yt,pred,average='macro'),'training_duration_ms':(time.perf_counter()-started)*1000}, {'evaluation_summary':{'accuracy':accuracy_score(yt,pred),'macro_f1':f1_score(yt,pred,average='macro')}});runs.append(run)
Path('reports').mkdir(exist_ok=True);Path('reports/mlflow-runs.json').write_text(json.dumps({'runs':runs,'tracking':'local file-backed MLflow','raw_text_logged':False},indent=2)+'\n');print(json.dumps({'runs':runs},indent=2))
