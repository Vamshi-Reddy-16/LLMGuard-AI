# Infrastructure decision record

## Decision

Use SQLite plus the bounded local executor for offline development, and prepare
PostgreSQL/Redis-backed service validation without silently switching modes.
Prefer a small Compose or single-host deployment for demonstrations; do not add
Kubernetes solely for portfolio completeness.

## Rationale

- The existing application repositories are SQLite-specific and require a
  deliberate persistence migration before PostgreSQL can be called supported.
- Redis is useful for cache/rate-limit coordination, but must remain an
  optimization and never an authorization source.
- Transformer inference is CPU-heavy and benefits from a separate bounded worker,
  but the current job API uses an in-process executor and is not yet a broker
  contract.
- Managed services improve availability but add cost and cloud-account scope;
  they remain optional, unprovisioned architecture.

## Rejected for this phase

Kubernetes, public databases, public Redis, automatic Terraform apply, and live
AWS deployment were rejected because they add risk without local verification or
explicit authorization.
