# SDK reference

The installable `sdk` package exposes one client: `LLMGuardClient`.

| Method | Purpose | Automatic retry |
|---|---|---|
| `analyze_prompt(text)` | Inspect a prompt | No |
| `analyze_context(text)` | Inspect retrieved context | No |
| `analyze_batch(texts)` | Batch gateway inspection | No |
| `analyze_rag_context(query, context)` | Secure RAG route | No |
| `submit_job(type, text, idempotency_key)` | Submit background work | No |
| `get_job(job_id)` / `wait_for_job(job_id)` | Poll job state | GET only |
| `get_model_status()` | Read detector metadata | GET only |
| `register_agent(...)` | Authorized agent registration | No |
| `authorize_tool(...)` | Request deterministic tool decision | No |
| `list_approvals()` | Read approval queue | GET only |
| `inspect_privacy(text)` | DLP inspection | No |

Connection failures return a structured `status=unavailable` result. HTTP
failures return `status=error`, a safe error category, status code and request
ID. Raw response bodies and credentials are not included.
