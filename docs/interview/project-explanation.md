# Project explanation

## One sentence

LLMGuard-AI is a local-first, explainable security gateway that inspects LLM
prompts, retrieved context and agent tool calls while keeping authorization and
human approval deterministic and independent of model predictions.

## Thirty-second pitch

AI applications can be manipulated through direct prompts, retrieved documents
and agent tool requests. LLMGuard combines rules, classical NLP and an optional
cached transformer to produce evidence and uncertainty, then applies tenant,
scope, schema and approval checks before any registered local tool can run. It
is packaged as a FastAPI service, React workspace and typed Python SDK, with
research reports and MLOps lifecycle controls.

## Two-minute structure

1. Explain the threat boundary: text is untrusted data and detection is not
   authorization.
2. Walk through React → FastAPI → auth/RBAC → policy → detectors → persistence.
3. Show the independent 3,211-row benchmark and distinguish it from the tiny
   synthetic fixture.
4. Demonstrate a denied tool call and an approval-bound side-effect request.
5. Close with limitations: local-first, partial PostgreSQL parity, limited MCP
   subset, no public deployment.
