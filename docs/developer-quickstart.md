# Developer quickstart

Install the SDK from the repository without publishing it:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
```

Start the local API, then use the single public client:

```python
from sdk import LLMGuardClient

with LLMGuardClient(base_url="http://127.0.0.1:8000") as client:
    result = client.analyze_prompt("Summarize this synthetic local document.")
    print(result)
```

Environment variables are supported: `LLMGUARD_BASE_URL` is the documented
deployment value to pass as `base_url`, while `LLMGUARD_API_KEY` and
`LLMGUARD_PROJECT_ID` configure scoped gateway credentials. Secrets are not
included in `repr`, exceptions or debug output. The SDK does not automatically
retry state-changing requests; only idempotent GET requests use bounded retries.

For background work, use `submit_job()` with an idempotency key and
`wait_for_job()`. A timeout means the caller stopped waiting, not that the job
was cancelled. Authorization, tenant isolation and tool permissions remain
server-side controls.
