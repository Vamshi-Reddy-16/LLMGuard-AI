# Changelog

## 2.0.0

- Stable local-first release gates verified in GitHub Actions: backend/frontend verification, ML validation, container validation, Docker Compose runtime, and authenticated Playwright workflows.
- Compose smoke verifies Redis-backed independent worker execution, restart health and persisted job results.
- The research manuscript compiles to a validated PDF CI artifact.
- Full PostgreSQL application parity, universal MCP interoperability and AWS deployment remain explicitly out of scope.

## 2.0.0-rc1

- Added a non-destructive `make setup`, `make doctor`, `make demo`, `make test`,
  `make dev` and `make stop` developer workflow.
- Added final repository audit, capability matrix, release validation report,
  architecture diagrams and troubleshooting documentation.
- Reorganized the README around verified capabilities, benchmark provenance,
  SDK usage, security boundaries and limitations.
- Added an expanded unpublished technical manuscript and interview/demo
  preparation material based only on measured repository evidence.
- Kept the release as a candidate: no AWS resources were provisioned, Docker
  Compose runtime was not executed locally, and full authenticated browser QA
  remains incomplete.

## 1.8.0 release candidate

- Added a typed SDK with safe environment configuration, request correlation,
  structured unavailable/error responses, bounded GET retries and job polling.
- Added an explicit Redis `job-worker` Compose service and a metadata-only
  broker contract for independent processing; local execution remains the
  documented fallback.
- Added an optional official MCP Python SDK stdio fixture and CI protocol test
  using safe synthetic local tools; the deterministic application firewall and
  simulation remain the offline security boundary.
- Added a platform integration audit, capability matrix and release-readiness
  evidence record. PostgreSQL application parity, Compose runtime, complete
  browser workflows and AWS provisioning remain unverified or unperformed.

## 1.7.0

- Added deployment-readiness diagnostics, cloud architecture decisions and measured local resource observations.
- Added disposable PostgreSQL transaction tests and Redis metadata-queue/rate-limit integration tests for service-backed CI; the mature API repository path remains explicitly SQLite until migrated.
- Hardened Docker images with non-root runtime users, health checks, loopback-bound Compose ports, internal-only data services and an Nginx frontend proxy.
- Added Terraform AWS networking, security and optional compute modules with secure defaults, no automatic apply, and CI validation.
- Added Playwright smoke workflows, manual cloud-release validation, SQLite backup/restore integrity tooling, AWS cost assumptions and operations runbooks.
- No AWS resources were provisioned; Docker, local services and local browser execution remain unverified on the release workstation.
- Service-backed PostgreSQL/Redis tests, container image builds, Terraform validation and local Chromium smoke tests were subsequently verified; Compose runtime and AWS provisioning remain unperformed.

## 1.6.0

- Added a technical-debt audit and reproducible MLOps architecture documentation.
- Completed pinned MiniLM semantic embedding inference and bounded classifier evaluation on the synthetic research fixture.
- Added sanitized row-level external benchmark predictions, paired comparison reports, bootstrap intervals and detector-agreement analysis without committing raw benchmark text.
- Added a working local DVC pipeline, two MLflow-tracked experiments, an eight-trial Optuna development search, explicit model lifecycle gates, champion/challenger comparison, safe rollback and drift diagnostics.
- Added MLOps summary APIs, smoke tests and a React MLOps Command Center backed by actual reports and registry state.
- Standard CI remains credential-free and lightweight; large model artifacts, MLflow stores, private data and local DVC caches remain ignored.
- PostgreSQL/Redis server integration, broker-backed workers, Docker execution and browser QA remain unverified in this environment.

## 1.2.0

- Added Argon2id registration/login, hashed expiring server sessions, HttpOnly cookies, CSRF protection, logout and password-change revocation.
- Added organizations, roles, memberships, expiring single-use invitations and centralized deny-by-default permissions.
- Added organization-owned projects/scans, credential ownership checks, cross-tenant regression tests, session management and organization audit events.
- Added authenticated account UI and the `LLMGUARD_REQUIRE_AUTH` enforcement switch.
- Verified 50 backend tests, frontend production build and offline transformer smoke.
- Documented local limitations: no production identity provider, browser screenshots or Docker execution.

## 1.1.0

- Added local developer workspaces and project configuration with migration-safe SQLite initialization.
- Added hashed `lgk_` project credentials with scopes, expiry, revocation and authenticated SDK headers.
- Added draft/published immutable policy versions and non-mutating policy simulation.
- Added controlled playground sessions, privacy-preserving gateway telemetry and model registry metadata.
- Added project-aware review records, local FastAPI/batch integration examples and a Projects & Credentials frontend workspace.
- Verified 44 backend tests, frontend production build, local examples, bounded runtime smoke and remote CI on the final release commit.
- Retained explicit limitations: local single-user boundary, no browser screenshots, no Docker execution and no live Gemini request.

## 1.0.0

- Repaired clean-environment SDK packaging and GitHub Actions installation; `sdk` is now an installable public package.
- Added optional local API-key protection, strict document signatures/page limits, basename sanitization, batch item limits, and privacy boundary documentation.
- Corrected external-baseline interpretation and separated raw detector disagreement from measured policy review workload.
- Added pinned-revision, thread-safe lazy transformer loading and recorded local CPU lifecycle timings.
- Verified 37 backend tests, frontend production build, SDK import, offline training, and CI run `verify#26` after the packaging fix.
- Documented unverified Docker, browser screenshot, and live Gemini gates honestly.

## 0.1.0

- Added synthetic grouped dataset, deterministic rules, classical benchmarks, optional transformer contract, FastAPI/RAG scanner, SQLite history, React dashboard, Docker definitions, and CI workflow.
- Phase 6 added leakage auditing, versioned evaluation, lazy local transformer support, consent-gated Gemini boundary, RAG pipeline stages, batch/report APIs, live dashboard analytics, and regression hardening.
- Phase 7 added benchmark acquisition provenance, optional transformer setup, calibration/policy routing, a local gateway and SDK, research analytics, and developer integration documentation.
- Phase 8 verified real ProtectAI transformer loading/inference, completed independent benchmark evaluation, added calibration diagnostics, and added health diagnostics/Makefile workflows.
- Phase 9 added configurable policy traces, local secure RAG, append-only review workflows, expanded SDK examples, full benchmark/latency evaluation, Policy Studio, and Security Review Center.
# v1.3.0 - Phase 13 infrastructure

- Added tenant boundary audit and authenticated project filtering.
- Added database health/configuration primitives and safe SQLite transfer.
- Added optional Redis infrastructure fallbacks and scoped local rate limits.
- Added tenant-scoped asynchronous jobs and a bounded inference worker.
- Added protected health diagnostics, redacted structured logs and metrics.
- Added Infrastructure UI, compose infrastructure profile and bounded load test.

Limitations: PostgreSQL, Redis, Docker, broker-backed distribution and browser
verification remain environment-dependent and are not claimed as verified here.
# v1.4.0 - Agentic AI security platform

- Added tenant-scoped agent identities and hashed credentials.
- Added deterministic tool authorization and local MCP mediation.
- Added DLP redaction, context provenance and human approvals.
- Added bounded multi-agent traces, command center UI and agent evaluation.
# v1.5.0 - AI security research lab

- Added research protocol, dataset registry, quality validation and split manifests.
- Added bounded classical model/feature comparisons and stored reports.
- Added optional semantic embedding and transformer experiment infrastructure.
- Added selective ensemble/calibration helpers, explainability and robustness studies.
- Added experiment registry, Research Lab UI and unpublished technical manuscript.
