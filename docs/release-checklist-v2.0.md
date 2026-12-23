# v2.0.0 release checklist

## Required gates

- [x] Backend regression suite passes.
- [x] Frontend test and production build pass.
- [x] SDK tests and import pass.
- [x] ML validation and service integration workflows pass on the previous
  release candidate.
- [ ] `compose-runtime` completes on GitHub Actions with backend, frontend,
  Redis and independent worker.
- [ ] `browser-e2e` completes with the authenticated release workflow and
  sanitized screenshots.
- [x] Offline setup/doctor/demo commands run without cloud credentials.
- [x] Credential scan is clean.
- [x] Documentation labels SQLite, PostgreSQL, MCP, Docker and AWS boundaries.

## Additional deliverable

- [ ] Research manuscript PDF compiles and is validated in CI.

## Explicitly out of scope

Full PostgreSQL repository migration, universal MCP interoperability and AWS
provisioning are not stable-release gates. Their limitations remain documented.

## Tag policy

Only after the two required runtime workflows pass and the final release
workflow is green may package metadata change from `2.0.0rc1` to `2.0.0` and an
annotated `v2.0.0` tag be created. A failed, skipped or unavailable gate keeps
the repository at release-candidate status.
