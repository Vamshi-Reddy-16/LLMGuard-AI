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
