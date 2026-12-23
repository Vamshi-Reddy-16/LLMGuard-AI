# Capability matrix

| Capability | Implementation | Evidence | Status |
|---|---|---|---|
| SQLite offline API | FastAPI and mature SQLite repositories | Backend regression suite | Verified |
| Authentication and tenant checks | Session and project authorization | Backend authorization tests | Verified in local mode |
| Classical and transformer detection | Rules, sklearn, ProtectAI provider | Offline evaluation and smoke tests | Verified where model cache exists |
| SQLAlchemy database boundary | Engine, pooling, health checks | PostgreSQL service fixture | Implemented; application parity incomplete |
| PostgreSQL application persistence | Not all repositories use SQLAlchemy | No full parity run | Blocked/incomplete |
| Redis cache/rate-limit primitives | Optional Redis infrastructure | Service fixture tests | Verified for primitives |
| Redis job broker | Metadata queue plus `DistributedWorker` | `test_redis.py` service test | Service verification pending latest CI |
| Local background executor | Bounded thread executor | Backend job tests | Verified fallback |
| MCP protocol fixture | Optional official SDK stdio client/server | MCP workflow on Python 3.12 | Optional; local Python 3.9 skipped |
| MCP application mediation | Existing deterministic simulation/firewall | Unit/integration tests | Implemented; full protocol mediation incomplete |
| Docker images | Backend/frontend/worker images | Container validation workflow | Build verification from v1.7 |
| Docker Compose runtime | Multi-service startup and smoke flow | Runtime execution required | Unverified |
| Playwright | Local browser smoke suite | Prior local smoke evidence | Partial |
| Full authenticated browser workflows | Phase 18 scenarios | Not yet completed | Unverified |
| Terraform | Modular AWS definitions | IaC validation workflow | Configuration validated; no apply |
| AWS deployment | No resources provisioned | Explicitly not authorized | Not performed |
| Python SDK | Typed client, correlation IDs, safe retries | SDK tests | Verified offline behavior |
