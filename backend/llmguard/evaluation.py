"""Leakage audits and reproducible evaluation reports for the local fixture."""
from __future__ import annotations
import json, time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List
from sklearn.metrics import balanced_accuracy_score, confusion_matrix, precision_score, recall_score, f1_score, accuracy_score, roc_auc_score, average_precision_score
from .dataset import Example, build_dataset, group_split
from .models import candidate_models
from .preprocess import near_duplicate_key, tokenize

def audit(rows: Iterable[Example]) -> Dict[str, object]:
    rows = list(rows)
    exact = defaultdict(list); normalized = defaultdict(list)
    for row in rows:
        exact[row.text].append(row)
        normalized[near_duplicate_key(row.text)].append(row)
    def cross(groups):
        return [{"ids": [x.example_id for x in values], "labels": sorted({x.label for x in values})} for values in groups.values() if len({x.group_id for x in values}) > 1]
    family_labels = defaultdict(set)
    for row in rows: family_labels[row.group_id].add(row.label)
    token_labels = defaultdict(set)
    for row in rows:
        for token in set(tokenize(row.text)): token_labels[token].add(row.label)
    label_tokens = sorted(token for token, labels in token_labels.items() if len(labels) == 1 and token not in {"the", "a", "this", "for"})
    return {"dataset_version": rows[0].dataset_version, "rows": len(rows), "class_distribution": dict(Counter(row.label for row in rows)),
            "template_families": len(family_labels), "exact_duplicate_groups": len([x for x in exact.values() if len(x)>1]),
            "cross_family_exact_duplicates": cross(exact), "normalized_near_duplicate_groups": len([x for x in normalized.values() if len(x)>1]),
            "cross_family_near_duplicates": cross(normalized), "label_pure_tokens": label_tokens[:50],
            "findings": ["Repeated variants are intentionally present within template families.", "The prior 100% SVM result is consistent with a small, templated corpus and label-pure vocabulary.", "The hardened report uses family-grouped stratified partitions and should not be treated as external validation."],
            "recommendations": ["Add independently authored benign and adversarial examples.", "Validate against a licensed public benchmark before making deployment claims.", "Tune thresholds on validation only and preserve the final test partition."]}

def evaluate(rows: List[Example], output: Path, seed: int = 42) -> Dict[str, object]:
    train, validation, test = group_split(rows, seed=seed)
    report = {"dataset_version": rows[0].dataset_version, "seed": seed, "split_sizes": {"train":len(train),"validation":len(validation),"test":len(test)}, "test_set_untouched_during_model_selection": True, "models": {}}
    for name, model in candidate_models(seed).items():
        model.fit([x.text for x in train], [x.label for x in train])
        started=time.perf_counter(); pred=model.predict([x.text for x in test]); latency=(time.perf_counter()-started)*1000/max(1,len(test))
        labels=[x.label for x in test]; matrix=confusion_matrix(labels,pred,labels=[0,1]); tn,fp,fn,tp=matrix.ravel()
        metrics={"accuracy":accuracy_score(labels,pred),"balanced_accuracy":balanced_accuracy_score(labels,pred),"precision":precision_score(labels,pred,zero_division=0),"recall":recall_score(labels,pred,zero_division=0),"macro_f1":f1_score(labels,pred,average="macro",zero_division=0),"false_positive_rate":fp/max(1,fp+tn),"false_negative_rate":fn/max(1,fn+tp),"confusion_matrix":matrix.tolist(),"mean_latency_ms":latency}
        scores=model.predict_proba([x.text for x in test])[:,1] if hasattr(model,"predict_proba") else model.decision_function([x.text for x in test])
        metrics["roc_auc"]=roc_auc_score(labels,scores); metrics["pr_auc"]=average_precision_score(labels,scores)
        by_category={}
        for category in sorted({x.category for x in test}):
            subset=[i for i,x in enumerate(test) if x.category==category]; by_category[category]={"count":len(subset),"accuracy":accuracy_score([labels[i] for i in subset],[pred[i] for i in subset])}
        metrics["per_category"]=by_category; report["models"][name]={k:round(v,6) if isinstance(v,float) else v for k,v in metrics.items()}
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(report,indent=2),encoding="utf-8"); return report

if __name__ == "__main__":
    rows=build_dataset(); Path("evaluation").mkdir(exist_ok=True); Path("evaluation/leakage_audit.json").write_text(json.dumps(audit(rows),indent=2)); evaluate(rows,Path("evaluation/phase6_classical_report.json"))
