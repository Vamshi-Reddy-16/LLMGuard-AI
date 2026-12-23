# Local monitoring

Project monitoring is based on actual gateway requests recorded in SQLite. Each event contains only project id, route, completed/failed status, latency and input character count. Authorization headers and raw prompt/document text are never written to telemetry. The API returns request count, status counts, mean/median/p95 latency and mean input length, with an explicit empty state when no gateway request exists.

This is local diagnostic telemetry, not an enterprise observability service. It has no authenticated multi-user dashboard, distributed aggregation, alerting or validated production drift detector. Research benchmark metrics remain separate from operational request metrics.
