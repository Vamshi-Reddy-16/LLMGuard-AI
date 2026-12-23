# Deployment readiness

Phase 17 treats deployment as a capability matrix, not as a configuration claim.
The diagnostic artifact is generated with:

```bash
PYTHONPATH=backend .venv/bin/python scripts/infrastructure_audit.py
```

| Target | Current state | Evidence | Release interpretation |
|---|---|---|---|
| SQLite local mode | Implemented and verified | 63 backend tests and offline workflows | Supported development mode |
| Native PostgreSQL | SQLAlchemy configuration exists | No local PostgreSQL service on this workstation | Requires service-backed CI/integration run |
| Native Redis | Optional cache/fallback exists | No local Redis service on this workstation | Requires service-backed CI/integration run |
| Broker-backed jobs | Not integrated into the API path | Current executor is bounded in-process threads | Do not claim distributed processing |
| Docker Compose | Definitions exist | Docker CLI unavailable locally | Validate in CI when available |
| Browser QA | E2E plan can be added | No local Chromium binary | Do not claim screenshots/interactions |
| AWS | Architecture only | No resources provisioned | Requires explicit authorization |

## Readiness gates

Before a real deployment, require authenticated API routes, HTTPS, managed secret
injection, database migrations, disposable PostgreSQL/Redis tests, worker health,
backup restoration evidence, dependency scanning, and a cost budget. Detector
outputs remain advisory and never grant authorization.
