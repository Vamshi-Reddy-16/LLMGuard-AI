# Privacy model

LLMGuard is local-first. Raw uploaded document bytes are not persisted. Scan results may include evidence spans because the user needs to inspect findings; local SQLite access must therefore be protected. Playground sessions store only project, policy, detector names and a small risk summary by default. Gateway telemetry stores aggregate counts, latency and input length, never raw text or authorization headers.

External provider transmission remains opt-in and consent-gated. Project credentials are hashed, listed only by prefix, and returned in full only at creation. The local project model is not a user-account system: do not expose it publicly without adding identity, ownership enforcement, TLS, CSRF protection and administrative authorization.
