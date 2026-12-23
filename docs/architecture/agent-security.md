# Agent and tool authorization

```mermaid
flowchart LR
  A[Agent identity] --> S[Scope and tenant checks]
  S --> SCH[Registered tool schema]
  SCH --> DLP[Privacy inspection]
  DLP --> DEC[Deterministic decision]
  DEC -->|approval required| APR[Human approval]
  DEC -->|allow| EXEC[Registered local handler]
  APR --> EXEC
  EXEC --> AUD[Sanitized audit event]
```

Unknown tools, invalid arguments, missing scopes and immutable denials are
rejected regardless of detector output.
