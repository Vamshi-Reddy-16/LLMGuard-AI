# System design interview notes

- **FastAPI:** typed HTTP boundary with validation, request IDs and structured
  health routes.
- **Authentication:** Argon2id accounts, hashed server sessions, CSRF and
  deny-by-default organization permissions.
- **Transactions:** approval consumption and lifecycle changes must be atomic;
  the SQLite repositories are the verified implementation.
- **Redis:** optional broker/cache/rate-limit service. Authorization cannot
  depend on Redis availability.
- **Workers:** API persists authoritative job state, publishes metadata and a
  separate worker processes the payload under at-least-once semantics.
- **Idempotency:** job keys prevent duplicate submissions for a project.
- **Docker/PostgreSQL:** prepared integration boundaries; Compose and full
  PostgreSQL application parity remain explicit gates.
