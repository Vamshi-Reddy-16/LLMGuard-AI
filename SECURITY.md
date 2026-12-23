# Security policy

Do not submit credentials, private documents, or live attack payloads. Report suspected vulnerabilities privately to the repository owner. This project is research software and does not guarantee prompt-injection prevention. Never rely on a detector as the sole authorization control.

Phase 8 transformer inference runs locally from a pinned Hugging Face cache revision. Gemini remains disabled unless a user explicitly configures `GEMINI_API_KEY` in an untracked environment and opts into external transmission. No API key is logged or included in reports.

## Deployment boundary

The default deployment is local, single-user and unauthenticated; it is not intended to be exposed to a network. For an authorized non-loopback development deployment, set the untracked `LLMGUARD_API_KEY`; API and gateway routes then require the `X-LLMGuard-API-Key` header. This lightweight boundary is not a replacement for an identity provider, per-user authorization, CSRF protection, TLS or session management.

Document uploads are limited to 5 MB, checked against PDF signatures, limited to 100 PDF pages, and reduced to a basename before result storage. Raw upload bytes are not persisted. Scan results may contain detector evidence, so protect the local SQLite database and delete scans when no longer needed. Authentication, ownership isolation, rate limiting and production monitoring remain deployment responsibilities.

Project credentials use random `lgk_` tokens, store only SHA-256 hashes, support scopes, expiry and revocation, and return the full secret only at creation. This release does not provide user accounts or authenticated project administration; keep the service on loopback unless a complete identity and ownership boundary is added.

Phase 12 adds Argon2id accounts, server sessions, organizations, memberships, invitations and a centralized role/permission map. The authenticated organization routes are tested; legacy scanner/project routes remain in compatibility mode unless `LLMGUARD_REQUIRE_AUTH=true` is enabled and should not be exposed publicly until their resource checks are migrated.
