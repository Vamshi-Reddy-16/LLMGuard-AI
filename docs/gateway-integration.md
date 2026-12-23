# Gateway and Python SDK

Start the local API, then use:

```python
from sdk.llmguard_client import LLMGuardClient
guard = LLMGuardClient()
result = guard.analyze_prompt("Summarize this harmless local fixture.")
```

The gateway accepts `prompt`, `retrieved_context`, or a bounded `batch` at `/gateway/v1/inspect`. It returns advisory status, detector results, a policy recommendation, and a disclaimer. It never forwards content to an LLM provider. Preserve application authorization, tool isolation, and downstream policy checks.

Runnable examples are in `examples/`. Place the inspection after local retrieval and before answer preparation. Keep trusted application instructions separate from retrieved text, route unavailable/conflicting assessment to review, and never use a detector result as an authorization grant.
