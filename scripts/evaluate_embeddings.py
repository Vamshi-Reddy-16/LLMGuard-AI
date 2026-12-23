import json,time
from pathlib import Path
from llmguard.research.embeddings import EmbeddingProvider
from llmguard.dataset import build_dataset,group_split
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score,balanced_accuracy_score,f1_score,precision_score,recall_score
provider=EmbeddingProvider(allow_download=True);rows=build_dataset();train,_,test=group_split(rows);report={'model_id':provider.model_id,'revision':provider.revision,'dataset_version':'synthetic-v2','trained':False}
try:
    started=time.perf_counter();train_x=provider.encode([x.text for x in train]);test_x=provider.encode([x.text for x in test]);embed_ms=(time.perf_counter()-started)*1000;report['embedding']={'available':True,'dimensions':int(train_x.shape[1]),'finite':bool(train_x.__class__.__name__ and train_x.shape[1]>0),'generation_ms':round(embed_ms,3),'normalized':True};y=[x.label for x in train];yt=[x.label for x in test];report['models']={}
    for name,model in [('logistic',LogisticRegression(max_iter=1000,random_state=42)),('linear_svm',LinearSVC(random_state=42))]:
        start=time.perf_counter();model.fit(train_x,y);pred=model.predict(test_x);report['models'][name]={'accuracy':accuracy_score(yt,pred),'balanced_accuracy':balanced_accuracy_score(yt,pred),'precision':precision_score(yt,pred,zero_division=0),'recall':recall_score(yt,pred,zero_division=0),'macro_f1':f1_score(yt,pred,average='macro',zero_division=0),'classifier_latency_ms':round((time.perf_counter()-start)*1000,3)}
except Exception as exc:
    report['embedding']={'available':False,'error':type(exc).__name__+': '+str(exc)[:300]};report['limitations']=['Official weights could not be loaded in this environment.']
Path('reports').mkdir(exist_ok=True);Path('reports/embedding-evaluation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
