"""Lazy, local-only transformer inference with an honest unavailable state."""
from __future__ import annotations
import importlib.util, os, time, threading
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, Optional

MODEL_REVISION="90c9989b1a342275dd0d1a95aad283c04e075671"
_MODEL_LOAD_LOCK = threading.Lock()

@dataclass(frozen=True)
class TransformerStatus:
    available: bool
    model_name: str
    device: str
    reason: str

class TransformerProvider:
    def __init__(self, model_name: Optional[str] = None, max_length: int = 256, allow_download: bool = False):
        self.model_name = model_name or os.getenv("LLMGUARD_TRANSFORMER_MODEL", "protectai/deberta-v3-base-prompt-injection-v2")
        self.max_length = max_length; self.allow_download = allow_download
        self._tokenizer = None; self._model = None
        self._load_error = None
    def status(self) -> TransformerStatus:
        if not importlib.util.find_spec("transformers"):
            return TransformerStatus(False, self.model_name, "cpu", "transformers is not installed; no weights were loaded")
        try:
            import torch
            use_mps=os.getenv("LLMGUARD_USE_MPS","false").lower() == "true"
            device = "mps" if use_mps and getattr(torch.backends, "mps", None) and torch.backends.mps.is_available() else "cpu"
            cache_root=Path(os.getenv('HF_HOME',str(Path.home()/'.cache/huggingface')))/'hub'
            repo='models--'+self.model_name.replace('/','--')
            snapshots=cache_root/repo/'snapshots'
            cached=any((p/'config.json').exists() and (p/'model.safetensors').exists() for p in snapshots.glob('*')) if snapshots.exists() else False
            return TransformerStatus(cached, self.model_name, device, ("cached weights available at revision "+MODEL_REVISION) if cached else "dependencies present but local weights are not cached")
        except Exception as exc:
            return TransformerStatus(False, self.model_name, "cpu", "torch unavailable: " + type(exc).__name__)
    def _load(self):
        if self._model is not None: return
        with _MODEL_LOAD_LOCK:
            if self._model is not None: return
            status = self.status()
            if not status.available: raise RuntimeError(status.reason)
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            kwargs = {"local_files_only": not self.allow_download, "revision": MODEL_REVISION}
            self._tokenizer = AutoTokenizer.from_pretrained(self.model_name, **kwargs)
            self._model = AutoModelForSequenceClassification.from_pretrained(self.model_name, **kwargs)
            self._model.to(status.device); self._model.eval()
    def predict(self, text: str) -> Dict[str, object]:
        if not isinstance(text, str) or not text.strip(): return {"status":"error", "reason":"text must be non-empty"}
        started=time.perf_counter(); status=self.status()
        if self._load_error: return {"status":"unavailable", "model":self.model_name, "device":status.device, "reason":self._load_error}
        if not status.available: return {"status":"unavailable", "model":self.model_name, "device":status.device, "reason":status.reason}
        try:
            self._load(); encoded=self._tokenizer(text, truncation=True, max_length=self.max_length, return_tensors="pt")
            encoded={key:value.to(status.device) for key,value in encoded.items()}
            truncated=bool(encoded["input_ids"].shape[1] >= self.max_length)
            import torch
            with torch.no_grad(): logits=self._model(**encoded).logits
            probabilities=torch.softmax(logits,dim=-1)[0].tolist(); label=int(max(range(len(probabilities)), key=lambda i: probabilities[i]))
            return {"status":"available", "model":self.model_name, "revision":MODEL_REVISION, "device":status.device, "label":label, "label_name":self._model.config.id2label.get(label,str(label)), "score":round(float(max(probabilities)),6), "truncated":truncated, "latency_ms":round((time.perf_counter()-started)*1000,3)}
        except Exception as exc:
            if status.device == "mps":
                try:
                    self._model.to("cpu")
                    encoded={key:value.to("cpu") for key,value in encoded.items()}
                    import torch
                    with torch.no_grad(): logits=self._model(**encoded).logits
                    probabilities=torch.softmax(logits,dim=-1)[0].tolist(); label=int(max(range(len(probabilities)), key=lambda i: probabilities[i]))
                    return {"status":"available", "model":self.model_name, "revision":MODEL_REVISION, "device":"cpu", "mps_fallback":True, "label":label, "label_name":self._model.config.id2label.get(label,str(label)), "score":round(float(max(probabilities)),6), "truncated":truncated, "latency_ms":round((time.perf_counter()-started)*1000,3)}
                except Exception:
                    pass
            self._load_error=type(exc).__name__ + ": local weights unavailable"
            return {"status":"unavailable", "model":self.model_name, "reason":self._load_error, "latency_ms":round((time.perf_counter()-started)*1000,3)}

