"""Explicit registry metadata for detectors and measured evaluation artifacts."""
from __future__ import annotations

from .transformer import MODEL_REVISION, TransformerProvider

def entries() -> list[dict[str, object]]:
    status = TransformerProvider().status()
    return [
        {"model_id": "rules", "version": "rules-v1", "type": "deterministic", "revision": None, "dataset_version": "synthetic-v2", "supported_input_length": 100000, "device": "cpu", "availability": "available", "limitations": "Heuristic findings; not calibrated probability."},
        {"model_id": "linear_svm", "version": "classical-v1", "type": "tfidf_linear_svm", "revision": None, "dataset_version": "synthetic-v2", "supported_input_length": 100000, "device": "cpu", "availability": "available", "limitations": "Synthetic training fixture; external performance is lower than transformer."},
        {"model_id": status.model_name, "version": "protectai-deberta-v3", "type": "pretrained_transformer", "revision": MODEL_REVISION, "dataset_version": "neuralchemy/prompt-injection-binary@96406c78", "supported_input_length": 256, "device": status.device, "availability": "available" if status.available else "unavailable", "limitations": "CPU is the validated device; MPS fallback is not claimed."},
    ]
