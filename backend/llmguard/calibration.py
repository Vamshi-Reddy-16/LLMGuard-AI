"""Validation-only score calibration and explicit handling policy."""
from __future__ import annotations
import json, math, random
from pathlib import Path
from typing import Dict, List, Tuple
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, precision_score, recall_score, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from .dataset import build_dataset, group_split
from .preprocess import normalize_text

DEFAULT_POLICY={"low_max":0.30,"review_max":0.70,"high_min":0.70,"abstain_disagreement":True}
def ece(labels, probs, bins=10):
    total=len(labels); value=0.0
    for i in range(bins):
        low=i/bins; high=(i+1)/bins; idx=[j for j,p in enumerate(probs) if low <= p < high or (i==bins-1 and low <= p <= high)]
        if idx: value += len(idx)/total*abs(sum(probs[j] for j in idx)/len(idx)-sum(labels[j] for j in idx)/len(idx))
    return value
def reliability_bins(labels, probs, bins=10):
    out=[]
    for i in range(bins):
        low=i/bins; high=(i+1)/bins; idx=[j for j,p in enumerate(probs) if low <= p < high or (i==bins-1 and low <= p <= high)]
        if idx: out.append({'lower':low,'upper':high,'count':len(idx),'mean_confidence':sum(probs[j] for j in idx)/len(idx),'empirical_rate':sum(labels[j] for j in idx)/len(idx)})
    return out
def bootstrap_ece(labels, probs, iterations=500, seed=42):
    rng=random.Random(seed); values=[]
    for _ in range(iterations):
        idx=[rng.randrange(len(labels)) for _ in labels]; values.append(ece([labels[i] for i in idx],[probs[i] for i in idx]))
    values.sort(); return {'lower_95':values[int(.025*len(values))],'upper_95':values[int(.975*len(values))-1]}
def fit_calibrator(seed=42):
    train, validation, test=group_split(build_dataset(),seed=seed)
    base=Pipeline([('tfidf',TfidfVectorizer(preprocessor=normalize_text,ngram_range=(1,2))),('model',LogisticRegression(max_iter=1000,random_state=seed))])
    models={}
    for method in ('sigmoid','isotonic'):
        calibrated=CalibratedClassifierCV(base,method=method,cv=3); calibrated.fit([x.text for x in train],[x.label for x in train]); models[method]=calibrated
    val_y=[x.label for x in validation]; val_p=calibrated.predict_proba([x.text for x in validation])[:,1]
    val_probs={method:model.predict_proba([x.text for x in validation])[:,1] for method,model in models.items()}
    selected=min(models,key=lambda method: sum((p-y)**2 for p,y in zip(val_probs[method],val_y))/len(val_y))
    calibrated=models[selected]; val_p=val_probs[selected]
    thresholds=[i/100 for i in range(10,91)]
    chosen=min(thresholds,key=lambda t: abs(recall_score(val_y,[p>=t for p in val_p],zero_division=0)-.9))
    test_y=[x.label for x in test]; test_p=calibrated.predict_proba([x.text for x in test])[:,1]
    report={"method":selected,"methods_compared":["sigmoid","isotonic"],"calibration_split":"training cross-validation","threshold_selection_split":"validation","test_untouched":True,"selected_threshold":chosen,"validation_ece":ece(val_y,val_p),"validation_reliability_bins":reliability_bins(val_y,val_p),"test_brier":brier_score_loss(test_y,test_p),"test_log_loss":log_loss(test_y,test_p),"test_ece":ece(test_y,test_p),"test_ece_bootstrap_95":bootstrap_ece(test_y,test_p),"test_reliability_bins":reliability_bins(test_y,test_p),"test_threshold_precision":precision_score(test_y,[p>=chosen for p in test_p],zero_division=0),"test_threshold_recall":recall_score(test_y,[p>=chosen for p in test_p],zero_division=0),"policy":DEFAULT_POLICY,"small_sample_warning":"Only 16 held-out synthetic examples make ECE intervals wide and calibration conclusions unstable."}
    return report
def decide(risk_score: float, disagreement: bool=False, policy: Dict[str,float]=None)->Dict[str,str]:
    policy=policy or DEFAULT_POLICY
    if disagreement and policy.get('abstain_disagreement',True): return {'decision':'abstain','recommendation':'manual_review','reason':'detectors disagree'}
    if risk_score >= policy['high_min']: return {'decision':'high_risk','recommendation':'hold_for_policy_check','reason':'risk indicator exceeds high threshold'}
    if risk_score >= policy['low_max']: return {'decision':'review','recommendation':'manual_review','reason':'uncertain or moderate risk indicator'}
    return {'decision':'low_indicator','recommendation':'allow_only_after_downstream_policy','reason':'low heuristic risk indicator'}
if __name__=='__main__':
    Path('evaluation/calibration_report.json').write_text(json.dumps(fit_calibrator(),indent=2))
