# Operations runbook

## Application unavailable

Check `/api/health`, `/api/ready`, process logs and the reverse-proxy health
check. Confirm that authentication is enforced and that the database is not
being exposed publicly. Restart only after collecting sanitized request IDs.

## Database failure or migration failure

Stop writes, preserve logs, verify the latest backup read-only, restore to a
disposable instance first, and validate schema plus tenant boundaries. Never
run a destructive migration or restore over a live database without explicit
approval.

## Redis or worker interruption

Treat Redis as degraded and do not report distributed processing as healthy.
Inspect queue depth, worker heartbeat, retry counts and authoritative job state.
The current production claim remains the bounded local executor unless the
service-backed worker path is enabled and verified.

## Model loading or latency failure

Use the classical offline detector fallback, inspect model-cache readiness and
resource usage, and keep authorization independent of detector output. Do not
download model weights automatically on an unreviewed production request.

## Failed release

Stop promotion, keep the previous image/model active, review CI artifacts and
rollback using the documented model lifecycle. Record the request ID, commit,
migration version and sanitized failure reason.
