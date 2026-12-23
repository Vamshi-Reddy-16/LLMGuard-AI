# Distributed processing

Phase 13 introduces a durable job contract at `/api/v1/jobs` with tenant
ownership, idempotency keys, bounded input validation and explicit states:
`queued`, `running`, `completed`, `failed`, `cancelled` and `retrying`.

The default local implementation uses a single bounded `ThreadPoolExecutor`.
Raw input is held only in the worker process memory while analysis runs; the
database stores an input hash, ownership metadata, state, sanitized failures
and the analysis result. Cancellation is best-effort once inference has
started. A process restart does not resume an in-memory task, so interrupted
jobs must be surfaced and retried by a future broker-backed worker.

Redis/Celery/RQ are not claimed as verified in this release. The API contract
is intentionally broker-neutral so a Redis-backed outbox and dedicated worker
can be added without changing authorization or state semantics.
