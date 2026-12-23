"""Optional transformer provider contract; no model download occurs implicitly."""
from dataclasses import dataclass
from typing import Dict, Optional

@dataclass(frozen=True)
class TransformerStatus:
    available: bool
    model_name: Optional[str]
    reason: str

class TransformerProvider:
    def __init__(self, model_name: str = "distilbert-base-uncased"):
        self.status = TransformerStatus(False, model_name, "Optional transformers dependency and weights are not installed.")
    def predict(self, text: str) -> Dict[str, object]:
        return {"status": "unavailable", "model": self.status.model_name, "reason": self.status.reason}

