"""Small privacy-preserving process metrics for local diagnostics."""
from __future__ import annotations
import threading, time

_lock = threading.Lock()
_requests = 0; _errors = 0; _latencies: list[float] = []

def observe(duration_ms: float, status_code: int) -> None:
    global _requests, _errors
    with _lock:
        _requests += 1
        if status_code >= 400: _errors += 1
        _latencies.append(duration_ms)
        if len(_latencies) > 1000: del _latencies[:-1000]

def snapshot() -> dict:
    with _lock:
        values = list(_latencies)
        return {"requests": _requests, "errors": _errors, "latency_ms": {"count": len(values), "mean": round(sum(values)/len(values), 3) if values else 0, "max": round(max(values), 3) if values else 0}}

def prometheus() -> str:
    item = snapshot()
    return "\n".join(["# HELP llmguard_http_requests_total HTTP requests observed", "# TYPE llmguard_http_requests_total counter", f"llmguard_http_requests_total {item['requests']}", "# HELP llmguard_http_errors_total HTTP error responses observed", "# TYPE llmguard_http_errors_total counter", f"llmguard_http_errors_total {item['errors']}", "# HELP llmguard_http_latency_ms_mean Mean request latency in milliseconds", "# TYPE llmguard_http_latency_ms_mean gauge", f"llmguard_http_latency_ms_mean {item['latency_ms']['mean']}", ""])
