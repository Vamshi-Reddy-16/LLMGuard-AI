"""Bounded local inference worker for the optional DeBERTa detector."""
from __future__ import annotations

import threading, time
from concurrent.futures import ThreadPoolExecutor
from .transformer import TransformerProvider


class InferenceWorker:
    def __init__(self, max_concurrency: int = 1, batch_size: int = 4, provider: TransformerProvider | None = None) -> None:
        self.max_concurrency = max(1, max_concurrency); self.batch_size = max(1, batch_size)
        self.provider = provider or TransformerProvider(); self._semaphore = threading.BoundedSemaphore(self.max_concurrency)
        self._executor = ThreadPoolExecutor(max_workers=self.max_concurrency, thread_name_prefix="llmguard-inference")
        self._ready = False; self._ready_lock = threading.Lock()

    def status(self) -> dict:
        status = self.provider.status()
        return {"ready": self._ready, "availability": status.available, "model": status.model_name, "device": status.device, "reason": status.reason, "max_concurrency": self.max_concurrency, "batch_size": self.batch_size}

    def warmup(self, text: str = "health check") -> dict:
        result = self.predict(text)
        with self._ready_lock: self._ready = result.get("status") == "available"
        return result

    def predict(self, text: str) -> dict:
        started = time.perf_counter()
        with self._semaphore:
            result = self.provider.predict(text)
        result["queue_and_worker_ms"] = round((time.perf_counter() - started) * 1000, 3)
        return result

    def predict_batch(self, texts: list[str]) -> list[dict]:
        if len(texts) > self.batch_size: raise ValueError(f"batch exceeds configured limit of {self.batch_size}")
        futures = [self._executor.submit(self.predict, text) for text in texts]
        return [future.result() for future in futures]

    def shutdown(self) -> None: self._executor.shutdown(wait=True, cancel_futures=True)
