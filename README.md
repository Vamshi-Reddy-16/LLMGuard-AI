# LLMGuard-AI

[![CI](https://github.com/Vamshi-Reddy-16/LLMGuard-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/Vamshi-Reddy-16/LLMGuard-AI/actions)

LLMGuard-AI is an explainable, local-first security gateway for LLM prompts,
RAG systems and autonomous AI agents. It combines deterministic evidence,
classical NLP, optional local transformer inference, privacy inspection,
tenant-aware authorization and human approval without treating a model score
as permission.

## What is verified

- FastAPI backend, React/Vite dashboard and installable typed Python SDK.
- SQLite offline mode with authentication, organization/project isolation,
  agent identities, tool schemas, approvals and audit-oriented workflows.
- Rule, TF-IDF and cached ProtectAI DeBERTa prompt-injection detection.
- Secure local RAG inspection, DLP redaction and research/MLOps artifacts.
- Redis metadata-only job contract and independent worker path in service CI.
- Optional official MCP Python SDK stdio fixture using safe synthetic tools.
- CI validation for backend, frontend, ML, service fixtures, container images
  and Terraform configuration.

## Architecture

```mermaid
flowchart LR
  U[Developer or application] --> F[React/Vite]
  F --> A[FastAPI gateway]
  A --> I[Authentication and RBAC]
  I --> P[Deterministic policy]
  P --> D[Rules + TF-IDF + optional DeBERTa]
  A --> DB[(SQLite verified local persistence)]
  A -. optional .-> R[(Redis broker/cache)]
  R -.-> W[Bounded worker]
```

See the complete design set in [`docs/architecture/`](docs/architecture/) and
the capability matrix in [`docs/final-code-audit.md`](docs/final-code-audit.md).

## Research result

The stored independent evaluation uses
[`neuralchemy/prompt-injection-binary`](https://huggingface.co/datasets/neuralchemy/prompt-injection-binary),
revision `96406c78b3da75dac9977cedad4d0db156a60bcf`, Apache-2.0, with 3,211
rows and no external training. ProtectAI DeBERTa measured **94.83% accuracy**
and **93.51% macro F1**; the stored rule/transformer OR ensemble measured
**95.20% accuracy** and **93.96% macro F1**. The transformer bootstrap 95%
accuracy interval is **94.02%–95.55%**. These are historical repository
measurements, not a guarantee of real-world security effectiveness. Complete
artifacts are in [`evaluation/`](evaluation/).

## Quickstart

Default development requires no cloud credentials, Redis, PostgreSQL, Docker,
Gemini key or new model download:

```bash
make setup
make doctor
make test
make dev
```

Open `http://127.0.0.1:5173`. Stop processes created by `make dev` with
`make stop`. Print deterministic synthetic fixtures with `make demo`. See
[`docs/quickstart.md`](docs/quickstart.md) and
[`docs/troubleshooting.md`](docs/troubleshooting.md).

## SDK

```python
from sdk import LLMGuardClient

with LLMGuardClient(base_url="http://127.0.0.1:8000") as client:
    result = client.analyze_prompt("Summarize this synthetic release note.")
    print(result)
```

The SDK supports `LLMGUARD_BASE_URL`, `LLMGUARD_API_KEY` and
`LLMGUARD_PROJECT_ID`. It does not print secrets, silently retry state-changing
requests or forward content to an external provider.

## Demonstration path

1. Analyze the benign and controlled suspicious prompt fixtures.
2. Open the RAG workspace and compare retrieved versus reviewed context.
3. Show an allowed and denied tool request, then an approval-bound request.
4. Inspect synthetic DLP redaction.
5. Open research/model analytics and explain the benchmark boundary.
6. Run `make doctor` and show optional dependency states honestly.

The five-minute interview script is in
[`docs/interview/demo-script.md`](docs/interview/demo-script.md).

## Testing and reproducibility

```bash
make test
make evaluate-offline
make evaluate-agents
make mlops-smoke
```

The standard suite is offline and credential-free. Dataset revisions, checksums
and limitations are documented in the research reports. Model weights and local
databases are excluded from Git.

## Security model and limitations

Inputs and retrieved documents are untrusted data. Detector findings are
advisory. Tool authorization requires identity, tenant ownership, scopes,
schema validation and policy checks; side-effect tools can require an
argument-bound human approval. Do not treat the project as certified production
security software.

Full PostgreSQL application persistence remains incomplete because mature route
repositories are SQLite-based. Docker Compose runtime and the complete
authenticated browser suite remain environment-dependent. MCP support is a
verified local subset rather than universal interoperability. AWS resources
have not been provisioned.

## Documentation

- [Quickstart](docs/quickstart.md)
- [Architecture](docs/architecture/overview.md)
- [Platform audit](docs/platform-integration-audit.md)
- [SDK reference](docs/sdk-reference.md)
- [Research manuscript](docs/research-paper.md)
- [Interview preparation](docs/interview/project-explanation.md)
- [Release readiness](docs/release-readiness-v1.8.md)

No repository license was added or changed by this phase. Review repository
licensing and third-party model/dataset terms before redistribution.
