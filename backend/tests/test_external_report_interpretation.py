import json
from pathlib import Path


def test_external_report_separates_majority_comparator_and_disagreement():
    report = json.loads(
        (Path(__file__).parents[2] / "evaluation" / "external_benchmark_full_report.json").read_text()
    )
    models = report["models"]
    assert models["majority"]["definition"].startswith("DummyClassifier fitted")
    assert models["external_evaluation_majority_comparator"]["confusion_matrix"] == [[0, 809], [0, 2402]]
    assert models["rule_or_transformer_ensemble"]["raw_detector_disagreement_rate"] == 0.5263157894736842
    assert models["rule_or_transformer_ensemble"]["review_rate"] is None
