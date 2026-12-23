# Phase 14 infrastructure validation

The Phase 13 baseline was re-run before agent-security work: 51 backend tests
passed and the Vite production build passed. The repository's remote `main`
matches `ab9589bbbdb6f8d3c0c1acb0609d5ce995a2ceda`.

| Capability | State | Evidence |
|---|---|---|
| SQLite persistence | Implemented and verified | Existing regression suite and migration fixture |
| SQLAlchemy configuration boundary | Implemented, SQLite verified | `llmguard.database.health()` |
| PostgreSQL service | Unverified | No local PostgreSQL service available |
| Redis cache/rate limiter | Local fallback verified | Redis server not available |
| Background jobs | Development fallback verified | Bounded local executor and job lifecycle smoke test |
| Broker-backed recovery | Planned/unverified | No broker service configured |
| Transformer inference | Previously CPU-verified | Lazy cached ProtectAI provider |
| Docker orchestration | Configuration present, unverified | Docker unavailable on this machine |

Agent security follows the same trust boundary: a human session or scoped agent
credential establishes identity, organization/project membership is checked on
the server, policy determines handling, and detector findings remain advisory.
No model result grants a tool permission.
