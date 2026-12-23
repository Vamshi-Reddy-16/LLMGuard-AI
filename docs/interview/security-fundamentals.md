# Security interview notes

Prompt injection is untrusted text attempting to influence an AI application.
Indirect injection arrives through documents or retrieval. LLMGuard scans these
inputs but never executes their instructions. Agent tools require registered
schemas, tenant ownership, scopes and deterministic policy decisions. Risky
side effects require an expiring, argument-bound human approval. DLP redacts
likely sensitive values without validating them against external systems. The
least-privilege rule is stronger than a model score: a benign request without a
scope is still denied.
