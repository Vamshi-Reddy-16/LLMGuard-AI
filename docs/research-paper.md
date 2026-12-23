# LLMGuard-AI: A Hybrid and Explainable Framework for Prompt-Injection Detection and Agentic AI Security

## Abstract

LLMGuard-AI is a local-first research platform combining deterministic evidence,
lexical classifiers, a cached transformer detector, privacy inspection, tenant
authorization and human approval. This manuscript reports repository-verified
measurements and distinguishes historical public-benchmark results from new
controlled fixtures. The system informs review; it does not guarantee security
or replace application authorization.

## Methodology

Synthetic-v2 is a small grouped development fixture. The independent artifact
is `neuralchemy/prompt-injection-binary`, Apache-2.0, revision
`96406c78b3da75dac9977ced4ad4d0db156a60bcf`, with 3,211 evaluated rows. The
independent test artifact was not used for training or threshold selection.

## Results

The stored external report measures ProtectAI DeBERTa at 0.948303 accuracy and
0.935129 macro F1, and its stored rule/transformer OR ensemble at 0.952040
accuracy and 0.939562 macro F1. The 128-row synthetic classical artifact
reports Linear SVM accuracy/macro F1 of 1.0; this is a templated fixture result,
not evidence of deployment effectiveness. New bounded classical comparisons
are in `reports/classical-model-comparison.json`.

Semantic embedding performance and new fine-tuning performance are not claimed:
MiniLM weights were not acquired and no fine-tuning run was performed.
Statistical paired tests are marked not run because row-level predictions were
not retained in the historical aggregate report.

## Security and limitations

Rules provide evidence spans; classical explanations provide signed TF-IDF
contributions. DLP redacts likely sensitive values before explanation. Agent
tool calls use identity, tenant, scope, schema and policy checks; detector
scores cannot grant permissions. Side-effect tools require expiring,
argument-bound human approval. Public benchmark overlap with pretrained model
data is unknown, and synthetic fixtures are not representative of production.

This is an unpublished technical manuscript. No peer-review or publication
claim is made.
