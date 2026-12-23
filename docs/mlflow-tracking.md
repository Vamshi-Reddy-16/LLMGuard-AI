# Local MLflow tracking

MLflow 2.19.0 is used with a local file-backed `mlruns/` directory. The bounded
runner logs two real synthetic-v2 classical experiments with parameters,
metrics, sanitized evaluation artifacts and hardware/Python tags. It does not
log raw prompts, credentials or model weights. The tracking directory is local
and should not be exposed publicly.

Run:

```bash
PYTHONPATH=backend .venv/bin/python scripts/run_mlflow_experiments.py
mlflow ui --backend-store-uri ./mlruns --host 127.0.0.1
```
