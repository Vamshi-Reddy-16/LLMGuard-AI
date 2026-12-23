# Docker deployment

The Compose file defines `backend`, `frontend`, optional-profile `postgres`,
optional-profile `redis`, and an optional inference worker. Development ports
are explicitly bound to loopback: frontend `127.0.0.1:8080` and backend
`127.0.0.1:8000`. PostgreSQL and Redis are internal-only services and are not
published to the host.

```bash
docker compose config
docker compose --profile infra up --build
```

The current workstation does not have Docker installed, so image builds and
runtime smoke tests are not claimed. The backend image runs as a non-root user;
the frontend uses an Nginx SPA fallback and proxies `/api/` and `/gateway/` to
the backend service. Model weights are not embedded in images and must be
provided through an explicitly managed cache if transformer inference is
enabled.

Before any cloud use, replace local placeholder credentials through secret
injection, enable HTTPS, set `LLMGUARD_REQUIRE_AUTH=true`, use a managed backup
strategy, and review resource limits.
