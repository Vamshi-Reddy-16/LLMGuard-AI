# Agent security evaluation

Run `make evaluate-agents` to generate
`reports/agent-security-evaluation.json`. The suite uses local in-memory
fixtures and reports authorization, privacy, approval, workflow and latency
measurements separately from the historical prompt benchmark. It does not
contact external providers or retrain models.

Fixture success demonstrates implementation behavior, not protection against
real-world adversaries.
