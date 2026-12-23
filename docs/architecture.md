# Architecture

The offline core normalizes text, applies explainable rules, and optionally scores a local TF-IDF model. The FastAPI layer treats prompts and retrieved documents as data, writes scan results to SQLite, and exposes JSON endpoints. The React client calls the API and never receives provider credentials.

```text
React/Vite UI -> FastAPI/Pydantic -> ensemble -> rules + classical model
                                      |-> SQLite scan history
untrusted TXT/PDF --------------------+
```

The transformer provider is lazy and local-only by default. If `transformers`/`torch` and local weights are absent, the response is explicitly `unavailable`; no download or fabricated transformer result occurs.

Phase 9 policy and review path:

```text
query -> local retrieval -> detector -> deterministic policy -> reviewed context
                                     |-> review record -> append-only events
```

Policy handling is independent from authorization. The gateway only returns advisory results; the host application retains tool and permission control.
## Developer platform additions

The local platform layer adds project configuration and a gateway credential boundary around the existing detector:

```text
local project -> scoped lgk credential -> gateway -> rules/classical/DeBERTa
       |                 |                     |             |
 policy versions     hashed key store      usage events   advisory result
       |                 |                     |
 policy simulation  revocation/expiry    aggregate monitoring
```

The project model is single-user and local-only. It is not a substitute for authenticated workspace membership or production tenant isolation.

Phase 12 adds the authenticated boundary: Argon2id user accounts create server sessions; sessions select active organization membership; centralized role permissions guard organization-owned projects, scans, credentials and administrative events. Project API keys remain separate bearer credentials for gateway integrations and never act as browser sessions.
