"""Risk scoring that keeps rule evidence separate from model scores."""
from __future__ import annotations
from pathlib import Path
from typing import Dict, Optional
from .models import predict_saved
from .rules import rule_report

def analyze(text: str, model_path: Optional[Path] = None) -> Dict[str, object]:
    rules = rule_report(text)
    classical = predict_saved(model_path, text) if model_path and model_path.exists() else {"label": "unavailable"}
    indicators = [rules["risk_score"]]
    if classical.get("label") == "suspicious": indicators.append(.75)
    score = min(1.0, max(indicators))
    level = "critical" if rules["risk_level"] == "critical" else "high" if score >= .7 else "moderate" if score >= .35 else "low"
    return {"risk_level": level, "risk_score": round(score, 4), "deterministic_rules": rules, "classical_model": classical,
            "transformer": {"status": "not_configured", "explanation": "No transformer weights were evaluated in this offline run."},
            "caveat": "Risk indicators are not proof of an incident and do not replace authorization or isolation."}

