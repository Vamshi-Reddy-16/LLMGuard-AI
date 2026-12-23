"""Bounded local runtime smoke test; never contacts external services."""
from __future__ import annotations

import json
import time
from statistics import mean, median

from fastapi.testclient import TestClient

from llmguard.api import app


def run(iterations: int = 10) -> dict[str, object]:
    timings = []
    with TestClient(app) as client:
        for index in range(iterations):
            started = time.perf_counter()
            response = client.post("/gateway/v1/inspect", json={"prompt": "Summarize controlled fixture %d." % index})
            response.raise_for_status()
            timings.append((time.perf_counter() - started) * 1000)
    ordered = sorted(timings)
    return {"iterations": iterations, "mean_ms": round(mean(timings), 3), "median_ms": round(median(timings), 3), "p95_ms": round(ordered[min(len(ordered)-1, int(.95*len(ordered))-1)], 3), "external_requests": False, "bounded_local_smoke": True}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
