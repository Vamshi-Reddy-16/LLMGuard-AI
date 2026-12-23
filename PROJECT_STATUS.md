# Project status

## Current phase

Phase 19 — v2.0.0 flagship portfolio release candidate.

Phase 18 release evidence is tracked in [docs/release-readiness-v1.8.md](docs/release-readiness-v1.8.md).

Phase 19 adds reproducible setup/doctor/demo commands, a concise evidence-based
README, architecture diagrams, final capability/release reports, an expanded
unpublished manuscript and interview preparation material. The release remains
candidate-only because Docker Compose runtime and the full authenticated
browser workflow are not verified on this workstation.

## Verified

- Repository initialized on `main`; no remote was present at project start.
- Python 3.9.6, Node.js 24.20.0, npm 11.19.0, and Postman CLI 1.88.0 are available.
- Python 3.12 is not installed on this machine. The project is currently written for Python 3.9+.
- Phase 1 tests: `4 passed`.
- Phase 1 training: completed with seed 42; 128 synthetic examples split into 96 train, 16 validation, and 16 test rows with group-level separation.
- Classical test report: majority macro F1 0.333333, Logistic Regression 0.811765, Linear SVM 1.0, Multinomial Naive Bayes 0.546559. The test is synthetic and intentionally small.
- CLI smoke test: a controlled prompt produced high risk with R001 and R003 evidence spans.
- Phase 2: ensemble and transformer-provider contract implemented; no transformer metrics are claimed because weights were not evaluated.
- Phase 3: FastAPI endpoints, SQLite scan history, TXT/PDF scanning, size/type limits, and API tests verified (`8 passed`).
- Phase 4: responsive React/Vite dashboard with prompt analysis, evidence highlighting, history, settings, theme toggle, loading/error/empty states, and live API integration; production build verified.
- Phase 5: Dockerfiles, Compose, CI workflow, release/security/deployment documentation, and environment template added. Docker execution is not verified because Docker is unavailable on this machine.
- Phase 6A: dataset schema metadata, leakage audit, and versioned classical evaluation report added. Audit found 35 repeated groups within template families, no cross-family duplicates, balanced labels, and label-pure vocabulary artifacts; backend remains `8 passed`.
- Phase 6B: lazy local transformer provider now reports model/device/availability, supports local-only loading, max length and truncation reporting, and never pretends to infer when dependencies/weights are absent. Ensemble responses include disagreement, uncertainty, routing, and latency fields.
- Phase 6C: optional Gemini provider added with backend-only environment configuration, explicit consent, bounded input/retries, typed status/error states, and offline tests. Live Gemini was not attempted because no authorized key was configured.
- Phase 6D: RAG pipeline stages, configurable document chunking, batch summaries, and printable JSON security reports added; workspace/API regression suite now passes `14 tests`.
- Phase 6E: dashboard now uses live scan/evaluation data and includes dashboard statistics, risk distribution, detector availability, prompt token estimate, RAG Security Lab pipeline, model analytics, responsive navigation, and theme switching. Frontend build verified.
- Phase 6F: CORS allowlist, request IDs/process timing headers, latency measurement, Unicode/oversize/deletion regression tests added. Final backend suite: `17 passed`; local offline detector mean latency over 20 calls: 0.0659 ms (not a throughput claim). Browser host was unavailable, so no browser screenshot or browser interaction is claimed.
- Phase 7A: reproducible public-benchmark acquisition script and explicit unavailable external report added. No external dataset was downloaded or scored because the local Hugging Face client is unavailable and license verification was not completed.
- Phase 7B: `torch 2.8.0`, `transformers 4.57.6`, `tokenizers`, `safetensors`, and `sentencepiece` installed in the local environment; Apple MPS is detected. The pinned ProtectAI model is Apache-2.0, but weight download was interrupted and no successful transformer prediction is claimed. `scripts/setup_transformer.py` provides the reproducible setup command.
- Phase 7C: sigmoid calibration, validation-only threshold selection, ECE/Brier/log-loss reporting, and explicit abstain/manual-review policy added. Calibration run: test Brier `0.17394`, test log loss `0.53361`, test ECE `0.29412`; these are synthetic-only.
- Phase 7D: local `/gateway/v1/inspect` endpoint and typed Python SDK added for prompt, context, document, batch, and model-status calls. Gateway tests pass; it remains advisory and never forwards content externally.
- Phase 7E: frontend research workspace now displays measured evaluation metrics, dataset version, detector limits, and developer integration examples for the local gateway. Frontend build and backend tests remain passing.
- Phase 7F: release documentation and optional transformer requirements added. Final browser automation and Docker execution remain unverified because those hosts/tools were unavailable; no screenshots or container claims are made.
- Phase 8A: official Hugging Face download completed with pinned revision `90c9989b1a342275dd0d1a95aad283c04e075671`; tokenizer and safetensors model load, label mapping `{0: SAFE, 1: INJECTION}`, CPU predictions, cached reuse, and API model status verified. MPS was tested and failed with `Placeholder storage has not been allocated on MPS device`; CPU is the safe validated path.
- Phase 8B: acquired and evaluated `neuralchemy/prompt-injection-binary` test data at revision `96406c78…` under Apache-2.0. Evaluated 1,000/3,211 rows with seed 42, no normalized overlap with synthetic data, and no external training. Transformer: accuracy `0.945`, balanced accuracy `0.9594`, macro F1 `0.9305`; Linear SVM: `0.638`, `0.7256`, `0.6238`.
- Phase 8C: calibration diagnostics now compare sigmoid/isotonic, report reliability bins and bootstrap ECE intervals, and keep threshold selection on validation. Corrected test ECE is `0.2695` with bootstrap 95% interval `[0.1589, 0.3977]`; the 16-row test set remains too small for a strong calibration claim.
- Phase 8D/8E/8F: Gemini environment check found no configured key and no SDK; no live request was made. Playwright CLI package is present but a local browser binary/access host was not available, so browser interactions/screenshots remain unverified. Docker is unavailable. `scripts/healthcheck.py` and `Makefile` commands added.
- Phase 9A: strict configurable policy profiles, deterministic policy traces, and policy API endpoints added. Backend tests: `26 passed`.
- Phase 9B: local TF-IDF RAG demo corpus, deterministic top-k retrieval, passage security inspection, policy filtering, raw-vs-reviewed context output, and controlled fixture tests added. Backend tests: `28 passed`.
- Phase 9C: append-only review records, state transitions, review event history, user-controlled scan deletion, and review API endpoints added. Backend tests: `30 passed`.
- Phase 9D: SDK expanded with RAG, policy, health, review, context-manager, and unavailable-state support. Three local examples ran against the live FastAPI backend; backend tests: `31 passed`.
- Phase 9E: full 3,211-row independent test split evaluation completed without external training/tuning. Transformer accuracy `0.9483`, macro F1 `0.9351`, mean/median/p95 latency `42.4/32.4/89.5 ms`; rule-or-transformer ensemble accuracy `0.9520`, macro F1 `0.9396`, review disagreement rate `52.6%`.
- Phase 9F: existing React workspace extended with live Policy Studio and Security Review Center navigation backed by policy/review APIs. Frontend build and backend regression suite pass.
- Phase 10A: SDK is now included in the installable package; CI installs the project before tests. Clean-environment reproduction passed, and GitHub Actions run `verify#26` is green on commit `9b7b747`.
- Phase 10C: external benchmark interpretation was corrected. The synthetic-trained majority baseline is distinct from the descriptive external-set majority comparator (always injection, accuracy `0.7481`, FPR `1.0`). The `0.5263` detector disagreement value is no longer labelled as review workload; policy-routed workload remains unmeasured from the aggregate report.
- Phase 10D: transformer loading is now guarded by a process-level lock and uses the pinned Hugging Face revision during local loading. On this machine, the recorded offline run measured cold initialization `1899.4 ms`, warm mean `29.5 ms`, median `29.4 ms`, p95 `30.9 ms` over 20 iterations; these are machine-specific measurements, not throughput claims.
- Phase 9G: final standard verification completed: backend `31 passed`, frontend production build passed, local SDK examples ran against FastAPI, full external report is committed, and credential/worktree checks are clean. Browser interactive QA and Docker remain unverified because those tools are unavailable.
- Phase 10H: v1.0.0 release documentation, package version, release checklist, CI badge, and verified/unverified boundary were finalized. Final local gate: backend `37 passed`, frontend `vite build` passed, root SDK import passed, offline training passed, and no credentials were found in tracked files.
- Phase 11A: local developer workspaces/projects, migration-safe project metadata, project-scoped hashed credentials, scope enforcement, expiry/revocation and project management endpoints added. Backend suite: `39 passed`. The release remains single-user/local-only; membership authentication is not claimed.
- Phase 11D/11E: controlled comparative playground sessions and project gateway monitoring added. Playground persistence omits raw input; telemetry stores aggregate request status, latency and input length only. Backend suite: `43 passed`.
- Phase 11H: model registry endpoint added with actual detector revisions, dataset provenance references, supported length, device and availability metadata. No model weights are committed.
- Phase 11J: full local regression suite passes `44 tests`; frontend production build passes; bounded runtime smoke and all local integration examples ran against FastAPI. Browser automation/screenshots and Docker remain unverified.
- Phase 11K: v1.1.0 versioning, release notes, developer platform documentation and explicit single-user/security limitations finalized. Final release gate is pending the remote CI run for the release commit.
- Phase 12A: Argon2id account registration/login, hashed expiring server sessions, HttpOnly cookies, CSRF validation, logout and password-change session revocation added. Authentication regression suite: `46 passed`.
- Phase 12B: organization records, active memberships, owner creation, invitation hashes/expiry/single-use acceptance and organization member listing added. Backend suite: `47 passed`.
- Phase 12F: server session listing/revocation and organization-scoped administrative audit event read APIs added. Events omit credentials, tokens, passwords and raw content. Backend suite: `50 passed`.
- Phase 12G/12H: authenticated account UI, organization/project ownership routes, credential authorization, tenant-isolation regression tests and migration documentation added. Backend suite: `50 passed`; frontend production build passes. Full browser authorization QA remains unavailable without Chromium.
- Phase 12I: v1.2.0 versioning and release notes finalized. Final local suite: `51 passed`, frontend production build passed, auth enforcement toggle tested, credential scan clean. Remote CI verification is pending the release commit.
- Phase 18A/G: platform integration audit and typed SDK completed. The SDK has correlation IDs, safe error states, bounded idempotent polling helpers, project context and no-secret repr behavior. The audit records actual component boundaries in `docs/platform-integration-audit.md` and `docs/capability-matrix.md`.
- Phase 18C: Redis-backed job submission now publishes metadata only when `LLMGUARD_JOB_MODE=redis`; an independent `DistributedWorker` consumes the job, retrieves the ephemeral shared-database payload, persists the result and removes the payload. The service integration workflow passed this path on commit `def630e`.
- Phase 18D: an optional official MCP Python SDK stdio fixture was added. The MCP workflow passed on Python 3.12; the local Python 3.9 environment skips it because the optional SDK requires a newer Python version.
- Phase 18I/J: local backend suite is `66 passed, 4 skipped`; frontend test/build passes. GitHub verify, ML validation, service integration and container image validation are green on the Phase 18 commits. Version metadata is now `1.8.0`.

## Not yet verified

- Interactive browser QA and screenshots: Playwright CLI is available, but Chromium is not installed in this environment.
- Docker execution: Docker is unavailable on the release workstation.
- Live Gemini request: no authorized key is configured.
- Full PostgreSQL application persistence: the SQLAlchemy engine/health boundary is verified against a service, but mature API repositories still use SQLite modules.
- Full Docker Compose runtime: Docker is unavailable on the release workstation; image validation is CI-only.
- Full authenticated Phase 18 browser workflows: prior local browser smoke exists, but the expanded workflow suite is not claimed as complete.
- AWS provisioning: not performed and requires explicit authorization.

## Limitations

The dataset in this portfolio project is synthetic and does not establish real-world security effectiveness. Detection is a risk signal, not authorization or proof of an incident.

# Phase 13 status

Implemented and locally verified:

- tenant-aware filtering for authenticated legacy scan, review, monitoring,
  playground and project/credential routes;
- SQLAlchemy database configuration and SQLite health diagnostics;
- safe SQLite migration/backup utility with measured 441-scan, 39-review,
  116-review-event fixture transfer and zero foreign-key violations;
- optional Redis-compatible cache/rate limiter with local fallback;
- durable job metadata, idempotency, bounded local execution and job API;
- inference worker lifecycle/batching contract with fixture tests;
- structured redacted request logging, metrics, readiness and infrastructure
  health APIs;
- responsive Infrastructure/job dashboard;
- compose topology and a local 20-request health smoke test.

Not verified in this environment:

- PostgreSQL integration (no local PostgreSQL service/driver configured);
- Redis server integration (fallback only);
- Docker image builds and container startup (Docker unavailable);
- broker-backed distributed jobs and multi-process worker recovery;
- browser automation/screenshots.

The default backend suite remains 51 passing tests. These results do not make
the project production-ready or establish enterprise scalability.
# Phase 14 status

Verified additions include agent identities, deterministic tool firewall, local
MCP-compatible simulation, DLP redaction, context provenance, single-use
approvals, bounded multi-agent workflow traces and Agent Security UI.

MCP is explicitly a local compatibility simulation. PostgreSQL, Redis server
mode, broker-backed workers, Docker and browser automation remain unverified.

# Phase 15 status

Research protocol, dataset registry, quality reports, classical experiments,
optional embedding/transformer infrastructure, calibration helpers,
explainability, controlled robustness, ablation artifacts, experiment registry
and Research Lab UI are implemented. Semantic weights and new fine-tuning were
not acquired, and paired statistical tests were not claimed without row-level
predictions.

# Phase 16 status

Verified additions include a technical-debt register, pinned MiniLM semantic
embedding inference, sanitized row-level predictions for the 3,211-row external
benchmark, bootstrap and paired detector reports, a working local DVC pipeline,
two MLflow-tracked experiments, an eight-trial bounded Optuna development
search, governed model candidate/validation/activation transitions, champion-
challenger comparison with safe rollback, privacy-preserving drift diagnostics,
MLOps smoke tests, ML validation CI, and an MLOps Command Center using real
backend reports.

Phase 16 local evidence: backend `63 passed`; frontend production build passed;
DVC `repro`, `status`, and `dag` completed; two MLflow runs were queried from
the local tracking store; the semantic encoder produced finite normalized
384-dimensional embeddings; and the registry/drift smoke workflow passed.
The external transformer benchmark remains the previously verified
3,211-row result (accuracy `0.9483`, macro F1 `0.9351`); semantic models were
measured only on the synthetic fixture and were not substituted for that
independent result. The bounded Optuna search did not demonstrate a development
improvement (best validation macro F1 `0.3333`), so no improvement claim is made.

Not verified here: PostgreSQL server integration, Redis server integration,
broker-backed distributed workers, Docker execution, and interactive browser QA.
Standard CI does not download research weights or require optional services.

# Phase 17 status

Implemented and pushed:

- deployment-readiness capability matrix and local resource audit;
- disposable PostgreSQL transaction/rollback integration test and service-backed
  PostgreSQL/Redis GitHub Actions workflow;
- safe Redis metadata broker contract, atomic Redis rate limiter and worker
  heartbeat primitive; the API remains on its verified bounded local executor;
- non-root backend/frontend container images, internal-only Compose data services,
  health checks and SPA/API reverse proxy;
- modular no-apply Terraform AWS demo modules and Terraform validation workflow;
- Playwright smoke-test definition and ephemeral Chromium CI workflow;
- SQLite backup, read-only integrity and foreign-key verification scripts;
- AWS deployment/cost/cleanup documentation and operations runbook.

Local Phase 17 evidence: infrastructure audit completed, frontend production
build passed, backup/restore test passed, and the existing backend suite remains
the release baseline. PostgreSQL, Redis, Docker, Terraform and browser binaries
were initially unavailable on this workstation; the official Terraform binary
and Chromium were acquired in user-level caches for validation. PostgreSQL and
Redis service-backed integration, container image builds and Terraform
validation passed in GitHub Actions. Local Playwright smoke tests passed with
Chromium 134 and two sanitized screenshots are committed. Docker Compose runtime,
full authenticated browser workflow coverage and AWS provisioning remain
unverified/not performed. AWS was not provisioned.
