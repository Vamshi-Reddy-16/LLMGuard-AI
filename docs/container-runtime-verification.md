# Container runtime verification

The release gate is the `compose-runtime` GitHub Actions workflow. It uses a
disposable SQLite volume, Redis, the backend, frontend and an independent
`job-worker`. It registers a synthetic account, creates a project, performs an
authenticated prompt scan, submits a Redis-backed job, polls its persisted
result, restarts the backend and worker, and then tears down all volumes.

This test does not establish PostgreSQL application parity. PostgreSQL remains
an independent service-fixture capability. It also does not download or require
the transformer model; the bounded job uses the offline registered handler.
