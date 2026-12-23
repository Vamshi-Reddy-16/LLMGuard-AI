# Final release report

## Release decision

LLMGuard-AI is a **v2.0.0 release candidate**, not a production certification.
The local-first gates that are executable on this workstation pass. The final
tag is intentionally withheld until the complete authenticated browser suite
and a real Docker Compose runtime are verified.

## What genuinely works

- Offline SQLite FastAPI application and deterministic security pipeline.
- Authentication, organization/project boundaries, agent identities, scoped
  tool authorization, approvals and privacy inspection under local tests.
- Cached CPU ProtectAI transformer inference and stored independent evaluation.
- Typed SDK, research reports, DVC/MLflow/registry helpers and MLOps smoke.
- Redis-backed metadata-only worker contract in service CI.
- Optional local MCP stdio fixture in Python 3.12 CI.

## What was tested

- Local backend regression: 66 passed, 4 integration skips.
- Frontend test/build: passed.
- Offline evaluation, agent evaluation and MLOps smoke: passed.
- Credential scan: clean.
- PostgreSQL/Redis service fixtures and container image validation: passed in
  GitHub Actions on prior Phase 18 commits.

## What remains experimental or partial

- PostgreSQL is a verified engine/fixture boundary, not complete application
  repository parity.
- MCP support covers a safe local subset, not arbitrary server interoperability.
- Redis worker semantics are at-least-once, not exactly-once.
- Research metrics are dataset-specific and cannot establish production safety.

## What was not deployed

No AWS resources, public service, managed database, managed Redis, or paid API
was provisioned. Docker Compose was not executed on this workstation. LaTeX was
not installed, so the manuscript was verified as source Markdown/TeX only.

## Release artifacts

- Capability matrix: [`reports/final-capability-matrix.json`](../reports/final-capability-matrix.json)
- Validation record: [`reports/final-release-validation.json`](../reports/final-release-validation.json)
- Architecture set: [`architecture/`](architecture/)
- Research manuscript: [`research-paper.md`](research-paper.md) and
  [`../research/paper.tex`](../research/paper.tex)
- Interview material: [`interview/`](interview/)
- Existing sanitized screenshots: [`screenshots/`](screenshots/)
