# Project API credentials

Create a local project, then create a project credential:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/projects \
  -H 'content-type: application/json' \
  -d '{"name":"Support assistant","category":"customer_support"}'

curl -X POST http://127.0.0.1:8000/api/v1/projects/PROJECT_ID/credentials \
  -H 'content-type: application/json' \
  -d '{"name":"local integration","scopes":["analyze:prompt","read:models"]}'
```

The response contains the `lgk_...` secret once. Store it in an untracked local environment variable; normal listing returns only its prefix, scopes, timestamps and revocation state. Use it as `Authorization: Bearer <secret>`.

Supported scopes are `analyze:prompt`, `analyze:document`, `analyze:context`, `analyze:batch`, `read:results` and `read:models`. Expired and revoked credentials are rejected. The key authorizes gateway access only; it never grants application tools or changes downstream authorization.

The SDK reads `LLMGUARD_API_KEY` and `LLMGUARD_PROJECT_ID` when explicit constructor values are not supplied:

```python
from sdk import LLMGuardClient
guard = LLMGuardClient()  # reads local environment configuration
result = guard.analyze_prompt("Summarize this controlled fixture.")
```

Credential administration is intentionally local-only in this release. Deployments requiring multiple users need an identity provider, authenticated administrative routes, ownership checks, TLS, CSRF protection and session controls before exposure beyond loopback.
