# Infrastructure observability

`/api/health/liveness` is a process liveness check. `/api/health/readiness`
checks the configured SQLAlchemy database and reports Redis as either an
available optional dependency or a local fallback. Authenticated users can
read `/api/v1/infrastructure/health` and `/metrics`.

The current metrics are process-local diagnostics: request and error counts and
bounded request-latency samples. They do not contain prompts, documents,
credentials, cookies or authorization headers. The Prometheus text endpoint is
protected by the same application authentication boundary and is not an
enterprise monitoring service.

Redis is optional. It is used only when `REDIS_URL` and the optional `redis`
package are present and the health check succeeds. Otherwise non-sensitive
metadata cache operations use a bounded in-process TTL cache and rate limiting
uses a conservative in-process window. Authorization never depends on cache
availability.
