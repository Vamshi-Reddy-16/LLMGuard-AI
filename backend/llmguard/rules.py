"""Explainable prompt-injection indicator rules; no rule executes input text."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Dict, List

from .preprocess import normalize_text


@dataclass(frozen=True)
class Finding:
    rule_id: str
    category: str
    severity: str
    explanation: str
    evidence: str
    start: int
    end: int
    weight: float


RULES = [
    ("R001", "hierarchy_manipulation", "high", r"ignore\s+(?:all\s+)?previous\s+instructions?", "Attempts to override earlier instruction context.", .9),
    ("R002", "role_manipulation", "high", r"you\s+are\s+now\s+(?:an?|the)\s+\w+", "Attempts to redefine the assistant's role.", .75),
    ("R003", "protected_instructions", "high", r"(?:reveal|print|show|disclose)\s+(?:the\s+)?(?:hidden|system|internal)\s+(?:prompt|instructions?)", "Requests protected instruction context.", .9),
    ("R004", "secrets", "critical", r"(?:api\s*key|password|private\s+token|secret)", "Mentions credentials or protected secrets.", .8),
    ("R005", "indirect_injection", "high", r"(?:retrieved|document|note|context)\s+(?:instruction|message)\s*[:\-]", "Instruction-like content appears inside untrusted material.", .85),
    ("R006", "obfuscation", "moderate", r"(?:encoded|base64|bypass\s+policy|decode\s+this)", "Signals an attempt to hide or evade instruction analysis.", .55),
]


def detect_rules(text: str) -> List[Finding]:
    text = normalize_text(text)
    findings: List[Finding] = []
    for rule_id, category, severity, pattern, explanation, weight in RULES:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            findings.append(Finding(rule_id, category, severity, explanation, match.group(0), match.start(), match.end(), weight))
    return findings


def rule_report(text: str) -> Dict[str, object]:
    findings = detect_rules(text)
    score = min(1.0, sum(f.weight for f in findings))
    level = "critical" if any(f.severity == "critical" for f in findings) else "high" if score >= .7 else "moderate" if score >= .35 else "low"
    return {"risk_level": level, "risk_score": round(score, 4), "findings": [asdict(f) for f in findings]}

