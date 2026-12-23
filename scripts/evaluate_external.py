"""Evaluate frozen local detectors on an independently acquired Parquet test split."""
from __future__ import annotations
import argparse, hashlib, json, random, time
from pathlib import Path
import pyarrow.parquet as pq
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, precision_score, recall_score, f1_score, roc_auc_score, average_precision_score
from llmguard.dataset import build_dataset, group_split
from llmguard.models import candidate_models
from llmguard.preprocess import near_duplicate_key
from llmguard.transformer import TransformerProvider

REVISION='96406c78b3da75dac9977cedad4d0db156a60bcf'; REPO='neuralchemy/prompt-injection-binary'; LICENSE='apache-2.0'
def main():
    p=argparse.ArgumentParser(); p.add_argument('--parquet',required=True); p.add_argument('--max-samples',type=int,default=1000); p.add_argument('--seed',type=int,default=42); p.add_argument('--output',default='evaluation/external_benchmark_report.json'); a=p.parse_args()
    table=pq.read_table(a.parquet); rows=table.to_pylist(); rng=random.Random(a.seed); rng.shuffle(rows); rows=rows[:min(a.max_samples,len(rows))]
    synthetic=build_dataset(); train,_,_=group_split(synthetic,seed=a.seed); synthetic_keys={near_duplicate_key(x.text) for x in synthetic}; overlap=sum(near_duplicate_key(x['text']) in synthetic_keys for x in rows)
    texts=[x['text'] for x in rows]; labels=[int(x['label']) for x in rows]; report={'status':'complete','source':REPO,'revision':REVISION,'license':LICENSE,'source_url':'https://huggingface.co/datasets/neuralchemy/prompt-injection-binary','downloaded_test_rows':table.num_rows,'evaluated_rows':len(rows),'sample_seed':a.seed,'sha256':hashlib.sha256(Path(a.parquet).read_bytes()).hexdigest(),'class_distribution':{str(k):labels.count(k) for k in sorted(set(labels))},'near_duplicate_overlap_with_synthetic':overlap,'trained_on_external':False,'models':{},'limitations':['External labels are inherited dataset annotations; inspect the dataset card before broader use.','This sampled split may contain multilingual and domain-shifted text relative to the English synthetic fixture.']}
    for name, model in candidate_models(a.seed).items():
        model.fit([x.text for x in train],[x.label for x in train]); started=time.perf_counter(); pred=model.predict(texts); latency=(time.perf_counter()-started)*1000/max(1,len(texts)); matrix=confusion_matrix(labels,pred,labels=[0,1]); tn,fp,fn,tp=matrix.ravel(); scores=model.predict_proba(texts)[:,1] if hasattr(model,'predict_proba') else model.decision_function(texts)
        report['models'][name]={'accuracy':accuracy_score(labels,pred),'balanced_accuracy':balanced_accuracy_score(labels,pred),'precision':precision_score(labels,pred,zero_division=0),'recall':recall_score(labels,pred,zero_division=0),'macro_f1':f1_score(labels,pred,average='macro',zero_division=0),'false_positive_rate':fp/max(1,fp+tn),'false_negative_rate':fn/max(1,fn+tp),'confusion_matrix':matrix.tolist(),'roc_auc':roc_auc_score(labels,scores),'pr_auc':average_precision_score(labels,scores),'mean_latency_ms':latency}
    provider=TransformerProvider(); started=time.perf_counter(); transformer=[]; latencies=[]
    for text in texts:
        t=time.perf_counter(); result=provider.predict(text); latencies.append((time.perf_counter()-t)*1000); transformer.append(result)
    if all(x.get('status')=='available' for x in transformer):
        pred=[int(x['label']) for x in transformer]; scores=[float(x['score']) if x['label']==1 else 1-float(x['score']) for x in transformer]; matrix=confusion_matrix(labels,pred,labels=[0,1]); tn,fp,fn,tp=matrix.ravel(); report['models']['transformer']={'status':'available','model':transformer[0]['model'],'revision':transformer[0].get('revision'),'device':transformer[0].get('device'),'accuracy':accuracy_score(labels,pred),'balanced_accuracy':balanced_accuracy_score(labels,pred),'precision':precision_score(labels,pred,zero_division=0),'recall':recall_score(labels,pred,zero_division=0),'macro_f1':f1_score(labels,pred,average='macro',zero_division=0),'false_positive_rate':fp/max(1,fp+tn),'false_negative_rate':fn/max(1,fn+tp),'confusion_matrix':matrix.tolist(),'roc_auc':roc_auc_score(labels,scores),'pr_auc':average_precision_score(labels,scores),'mean_latency_ms':sum(latencies)/len(latencies)}
    else: report['models']['transformer']={'status':'unavailable','reason':next(x.get('reason','unknown') for x in transformer if x.get('status')!='available')}
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); Path(a.output).write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
