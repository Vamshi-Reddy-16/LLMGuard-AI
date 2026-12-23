# Distributed workers

The verified application path remains the bounded in-process executor in
`llmguard.jobs`; it is safe for local development but is not a distributed
worker system. Phase 17 adds `RedisJobBroker` as an explicit Redis list contract
for safe job metadata, plus atomic rate limiting and worker heartbeats. It never
places raw prompts, documents, credentials or session data in Redis messages.

The API should only enable this broker after the authoritative job database is
shared and an outbox/reconciliation process handles the transaction-to-queue
boundary. A worker must claim a job, update authoritative state transactionally,
heartbeat, and recover or mark stale jobs after interruption. Redis outage must
be visible as degraded infrastructure; it must not silently be reported as
healthy distributed processing.

Service-backed verification is in `backend/tests/integration/test_redis.py` and
the `service-integration` GitHub Actions workflow. No local Redis server was
available during this release workstation run.
