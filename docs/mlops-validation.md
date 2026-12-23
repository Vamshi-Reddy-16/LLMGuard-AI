# MLOps validation

The lightweight CI workflow validates schemas, deterministic splits, the
model-lifecycle state machine and drift helpers without downloading transformer
or embedding weights. Full DVC/MLflow/Optuna runs remain local optional
research jobs because standard CI is intentionally credential-free and
resource-conscious.
