# Local deployment modes

## Minimal offline mode

```bash
PYTHONPATH=backend .venv/bin/uvicorn llmguard.api:app --reload
cd frontend && npm run dev
```

This uses SQLite, a local process cache/rate limiter and the synchronous job
executor. The transformer remains lazy and uses only the pinned local cache.

## Compose topology

`docker-compose.yml` always contains the backend/frontend pair. PostgreSQL,
Redis and the dedicated worker are under the explicit `infra` profile:

```bash
docker compose --profile infra up --build
```

Docker was not installed on the development machine during Phase 13, so image
builds and container health checks are unverified. The profile does not embed
credentials and does not expose PostgreSQL or Redis host ports.

## Bounded local load test

With the backend running:

```bash
PYTHONPATH=backend .venv/bin/python scripts/load_test.py --requests 20
```

The harness is a small local smoke measurement, not an enterprise scalability
claim. It reports request count, error rate, mean, median, p95 and p99 latency.
