# v1.8 release readiness

This is a local-first release candidate record. It does not claim AWS
deployment, production certification, or complete PostgreSQL repository parity.

| Gate | Result | Evidence |
|---|---|---|
| Backend regression | PASS | `.venv/bin/python -m pytest -q`: 66 passed, 4 skipped |
| Frontend test/build | PASS | `npm run test` and `npm run build` |
| SDK package/import | PASS | SDK tests and installable package path |
| Redis service path | PASS in CI | [service integration run](https://github.com/Vamshi-Reddy-16/LLMGuard-AI/actions/runs/51432995102) |
| PostgreSQL engine fixture | PASS in CI | Same service integration run; not full app persistence |
| Real MCP fixture | PASS in CI | [MCP workflow](https://github.com/Vamshi-Reddy-16/LLMGuard-AI/actions/runs/51432363404) |
| Container image build | PASS in CI | [container validation](https://github.com/Vamshi-Reddy-16/LLMGuard-AI/actions/runs/51433095210) |
| Docker Compose runtime | BLOCKED | Docker is unavailable on the release workstation |
| Full authenticated browser workflows | PARTIAL | Prior local smoke exists; Phase 18 full workflow not completed |
| Terraform validation | PASS in prior CI | No `terraform apply` performed |
| AWS deployment | NOT PERFORMED | Requires explicit authorization |

## Supported modes

### Minimal offline

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
PYTHONPATH=backend python -m pytest -q
PYTHONPATH=backend uvicorn llmguard.api:app --reload
```

### Redis worker mode

Use a private Redis and shared SQLite path, then start the API with
`LLMGUARD_JOB_MODE=redis` and a separate process with
`python -m llmguard.distributed_worker`. Queue messages contain identifiers and
hashes; the input payload remains in the shared database and is removed after
completion. This mode is at-least-once and is not exactly-once processing.

### Compose candidate

```bash
LLMGUARD_JOB_MODE=redis docker compose --profile infra up --build
```

This command is documented but not claimed as executed on the release
workstation. The `job-worker` service is explicit in the Compose topology.

## Release decision

The repository is a verified local/service-CI release candidate. A `v1.8.0`
tag should be created only after a Docker runtime or equivalent CI Compose smoke
test and the full authenticated browser suite pass. No public cloud resource
was provisioned.
