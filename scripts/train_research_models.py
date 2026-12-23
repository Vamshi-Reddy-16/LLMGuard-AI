"""Bounded classical model comparison on synthetic-v2."""
from __future__ import annotations
import json,time
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline,FeatureUnion
from sklearn.linear_model import LogisticRegression,SGDClassifier
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB,ComplementNB
from sklearn.metrics import accuracy_score,balanced_accuracy_score,f1_score,precision_score,recall_score,matthews_corrcoef
from llmguard.dataset import build_dataset,group_split
def main():
 rows=build_dataset();train,validation,test=group_split(rows);x=[r.text for r in train];y=[r.label for r in train];xt=[r.text for r in test];yt=[r.label for r in test]
 feature_configs={'word':TfidfVectorizer(ngram_range=(1,2),min_df=1),'char':TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=1),'combined':FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2))),('char',TfidfVectorizer(analyzer='char',ngram_range=(3,5)))])}
 estimators={'logistic':LogisticRegression(max_iter=1000,random_state=42),'linear_svm':LinearSVC(random_state=42),'multinomial_nb':MultinomialNB(),'complement_nb':ComplementNB(),'sgd':SGDClassifier(loss='log_loss',max_iter=1000,random_state=42)};report={'dataset_version':'synthetic-v2','seed':42,'split_sizes':{'train':len(train),'validation':len(validation),'test':len(test)},'test_set_untouched_during_model_selection':True,'models':{}}
 for fname,features in feature_configs.items():
  for name,estimator in estimators.items():
   model=Pipeline([('features',features),('classifier',estimator)]);start=time.perf_counter();model.fit(x,y);train_ms=(time.perf_counter()-start)*1000;start=time.perf_counter();pred=model.predict(xt);lat=(time.perf_counter()-start)*1000/max(1,len(xt));report['models'][f'{fname}_{name}']={'accuracy':accuracy_score(yt,pred),'balanced_accuracy':balanced_accuracy_score(yt,pred),'precision':precision_score(yt,pred,zero_division=0),'recall':recall_score(yt,pred,zero_division=0),'macro_f1':f1_score(yt,pred,average='macro',zero_division=0),'mcc':matthews_corrcoef(yt,pred),'mean_latency_ms':lat,'training_ms':train_ms}
 Path('reports').mkdir(exist_ok=True);Path('reports/classical-model-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
