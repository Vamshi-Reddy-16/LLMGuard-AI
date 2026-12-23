# Transformer inference worker

`InferenceWorker` owns one lazy `TransformerProvider`, bounds concurrency with a
semaphore and supports small bounded batches. It does not download weights on
request. CPU is the supported path; model availability and device are reported
from the provider rather than inferred from package imports.

Run the bounded local smoke benchmark with:

```bash
PYTHONPATH=backend .venv/bin/python scripts/worker_benchmark.py
```

The output is machine-specific and should be retained as a measured artifact,
not generalized into a throughput claim. If the cached model is unavailable,
the script reports unavailable predictions and does not fabricate latency.
