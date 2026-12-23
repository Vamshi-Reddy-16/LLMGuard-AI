# LLMGuard-AI: An Explainable Multi-Layer Framework for Prompt-Injection Detection and Secure Agentic AI

*Unpublished technical manuscript; no peer-review or publication claim is made.*

## Abstract

LLMGuard-AI is a local-first defensive platform that separates advisory text
classification from deterministic authorization. It combines rule evidence,
lexical classifiers, a pinned local DeBERTa detector, privacy inspection,
tenant-aware policy checks and human approval for agent actions. The repository
also records reproducible research and MLOps artifacts. This report presents
the measured public-benchmark results and the system's limitations rather than
claiming general protection against prompt injection.

## 1. Problem and objectives

Prompt injection can occur in direct user input, retrieved documents and agent
tool proposals. The engineering objective is to provide evidence and safe
handling recommendations while ensuring that permissions, isolation and tool
execution remain outside the model's authority.

Research questions cover lexical generalization, contextual transformer
features, calibration, robustness to benign variation, explanation usefulness
and runtime trade-offs.

## 2. System architecture

The application path is React/Vite → FastAPI → authentication/RBAC → policy →
rules/classical/optional transformer → SQLite persistence. RAG passages carry
provenance and are inspected before reviewed-context preparation. Agent calls
must pass identity, tenant, scope, schema and approval checks before registered
local handlers execute.

## 3. Dataset methodology

The development fixture is `synthetic-v2`, a small grouped dataset. Its perfect
Linear SVM result is a fixture measurement and not real-world evidence. The
independent artifact is
`neuralchemy/prompt-injection-binary`, revision
`96406c78b3da75dac9977cedad4d0db156a60bcf`, Apache-2.0, SHA-256
`bdc604c37aaadfb226d1800f72257f0f30040171d19baa62d6d568ba503bede6`, with
3,211 evaluated rows: 809 benign and 2,402 injection examples. The external
partition was not used for training or threshold selection. Pretrained-model
training overlap is unknown.

## 4. Methods

Word/character TF-IDF provides a sparse, inspectable baseline. Logistic
Regression, Linear SVM and Naive Bayes variants are trained only on development
partitions. The ProtectAI DeBERTa prompt-injection classifier is loaded lazily
from a pinned local cache and CPU is the validated device. Semantic and
fine-tuning experiments remain optional and are not presented as measured when
the corresponding run is absent.

Calibration and ensemble policy thresholds are validation-only concerns. A
calibrated score is still advisory; it cannot authorize a tool.

## 5. Results

The stored full external report measures:

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| ProtectAI DeBERTa | 94.83% | 93.51% |
| Rule/transformer OR ensemble | 95.20% | 93.96% |

The transformer accuracy bootstrap 95% interval is 94.02%–95.55% in the stored
confidence report. These values are historical repository measurements. The
ensemble is not evidence that a policy should automatically allow or block an
application action.

## 6. Explainability and agent security

Rules provide evidence spans; classical models provide signed feature
contributions; policy traces explain deterministic handling. These artifacts do
not prove intent. DLP redaction avoids exposing likely sensitive values in
reports. Tool authorization is independent: a benign-looking request without a
registered scope is denied, and an approval is bound to the exact invocation
hash and expiration window.

## 7. MLOps and reproducibility

The repository contains DVC metadata, local MLflow/Optuna experiments, model
registry lifecycle states, validation gates, champion/challenger helpers,
rollback logic and aggregate drift diagnostics. These are local research and
engineering workflows, not a hosted production control plane.

## 8. Limitations and ethics

The benchmark is public and may overlap unknown pretrained data. Synthetic-v2
is small and templated. False positives and false negatives remain possible.
MCP coverage is a verified local subset, PostgreSQL application persistence is
not complete, Docker Compose runtime is environment-dependent, and no cloud
deployment was performed. The system should be used with least privilege,
human oversight and explicit retention controls.

## 9. References

See [`research/references.bib`](../research/references.bib). Important sources
include the DeBERTa paper, Sentence-BERT, the scikit-learn TF-IDF
documentation, the Hugging Face dataset card and the official MCP SDK
documentation.
