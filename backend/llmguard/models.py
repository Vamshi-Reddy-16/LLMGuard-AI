"""Classical model training, evaluation, and safe local artifact handling."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Dict, Iterable, Tuple

from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from joblib import dump, load

from .dataset import Example, group_split
from .preprocess import normalize_text


def _pipeline(estimator):
    return Pipeline([("tfidf", TfidfVectorizer(preprocessor=normalize_text, lowercase=True, ngram_range=(1, 2), min_df=1)), ("model", estimator)])


def candidate_models(seed: int = 42):
    return {
        "majority": _pipeline(DummyClassifier(strategy="most_frequent")),
        "logistic_regression": _pipeline(LogisticRegression(max_iter=1000, random_state=seed)),
        "linear_svm": _pipeline(LinearSVC(random_state=seed)),
        "multinomial_nb": _pipeline(MultinomialNB()),
    }


def _scores(model, texts):
    if hasattr(model, "predict_proba"):
        return model.predict_proba(texts)[:, 1]
    if hasattr(model, "decision_function"):
        return model.decision_function(texts)
    return model.predict(texts)


def metrics(model, texts, labels) -> Dict[str, object]:
    predicted = model.predict(texts)
    scores = _scores(model, texts)
    matrix = confusion_matrix(labels, predicted, labels=[0, 1])
    tn, fp, fn, tp = matrix.ravel()
    result = {
        "accuracy": accuracy_score(labels, predicted), "precision": precision_score(labels, predicted, zero_division=0),
        "recall": recall_score(labels, predicted, zero_division=0), "f1": f1_score(labels, predicted, zero_division=0),
        "macro_f1": f1_score(labels, predicted, average="macro", zero_division=0),
        "false_positive_rate": fp / max(1, fp + tn), "false_negative_rate": fn / max(1, fn + tp),
        "confusion_matrix": matrix.tolist(),
    }
    if len(set(labels)) < 2:
        result["roc_auc"] = None
        result["pr_auc"] = None
    else:
        try:
            result["roc_auc"] = roc_auc_score(labels, scores)
            result["pr_auc"] = average_precision_score(labels, scores)
        except ValueError:
            result["roc_auc"] = None
            result["pr_auc"] = None
    return {key: round(value, 6) if isinstance(value, float) else value for key, value in result.items()}


def train_and_evaluate(rows: Iterable[Example], output_dir: Path, seed: int = 42) -> Dict[str, object]:
    train, validation, test = group_split(list(rows), seed=seed)
    models = candidate_models(seed)
    for name, model in models.items():
        model.fit([r.text for r in train], [r.label for r in train])
    results = {name: metrics(model, [r.text for r in test], [r.label for r in test]) for name, model in models.items()}
    best = max((name for name in models if name != "majority"), key=lambda name: results[name]["macro_f1"])
    output_dir.mkdir(parents=True, exist_ok=True)
    dump(models[best], output_dir / f"{best}.joblib")
    report = {"seed": seed, "dataset": "synthetic", "split_sizes": {"train": len(train), "validation": len(validation), "test": len(test)}, "best_model": best, "models": results}
    (output_dir / "classical_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (output_dir / "metadata.json").write_text(json.dumps({"artifact": best, "label_mapping": {"0": "benign", "1": "suspicious"}, "dataset": "synthetic", "seed": seed}, indent=2), encoding="utf-8")
    return report


def predict_saved(model_path: Path, text: str) -> Dict[str, object]:
    if not model_path.is_file() or model_path.suffix != ".joblib":
        raise ValueError("model path must point to a local .joblib artifact")
    model = load(model_path)
    started = time.perf_counter()
    label = int(model.predict([text])[0])
    elapsed_ms = (time.perf_counter() - started) * 1000
    return {"label": "suspicious" if label else "benign", "latency_ms": round(elapsed_ms, 3)}

