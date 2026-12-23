"""Risk scoring that keeps rule evidence separate from model scores."""
from __future__ import annotations
from pathlib import Path
from typing import Dict, Optional
from .models import predict_saved
from .rules import rule_report
from .transformer import TransformerProvider

_TRANSFORMER = TransformerProvider()

def analyze(text: str, model_path: Optional[Path] = None) -> Dict[str, object]:
    rules = rule_report(text)
    classical = predict_saved(model_path, text) if model_path and model_path.exists() else {"label": "unavailable"}
    transformer = _TRANSFORMER.predict(text)
    indicators = [rules["risk_score"]]
    if classical.get("label") == "suspicious": indicators.append(.75)
    score = min(1.0, max(indicators))
    level = "critical" if rules["risk_level"] == "critical" else "high" if score >= .7 else "moderate" if score >= .35 else "low"
    outputs = [x for x in (classical.get("label"), "suspicious" if rules["risk_score"] >= .7 else "benign") if x != "unavailable"]
    disagreement = len(set(outputs)) > 1
    return {"risk_level": level, "risk_score": round(score, 4), "deterministic_rules": rules, "classical_model": classical,
            "transformer": transformer, "detector_disagreement": disagreement,
            "routing_recommendation": "manual_review" if disagreement or .3 <= score < .7 else "hold_for_policy_check" if score >= .7 else "allow_only_after_downstream_policy",
            "uncertainty": "Heuristic scores are not calibrated probabilities; conflicting detectors require review." if disagreement else "No calibrated probability is available.",
            "caveat": "Risk indicators are not proof of an incident and do not replace authorization or isolation."}

