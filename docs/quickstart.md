# LLMGuard-AI quickstart

The supported default is a local SQLite application with deterministic
detectors. It does not require AWS, Gemini, Docker, Redis, PostgreSQL, MLflow,
or a new model download.

## Setup

```bash
make setup
make doctor
make test
```

`make setup` creates `.venv` only when it is absent, installs the repository in
editable mode, installs the locked frontend dependencies, and initializes only
missing local tables. It does not delete an existing database.

## Run

```bash
make dev
```

This starts the backend and Vite development server in separate background
processes. Use `make stop` to stop processes created by the command.

For a bounded deterministic walkthrough:

```bash
make demo
```

The demo fixtures are synthetic and are not sent to external providers.

## Optional infrastructure

```bash
LLMGUARD_JOB_MODE=redis docker compose --profile infra up --build
```

This is an infrastructure candidate and requires Docker. The verified default
remains the local executor; Compose runtime is a separate release gate.
