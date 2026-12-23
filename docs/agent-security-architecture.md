# Agent security architecture

```mermaid
flowchart LR
  A[Agent request] --> I[Agent identity and scoped credential]
  I --> T[Tenant and project authorization]
  T --> S[Tool schema and argument validation]
  S --> P[Deterministic policy]
  P --> H{Human approval required?}
  H -- yes --> Q[Single-use approval record]
  H -- no --> X[Registered local execution adapter]
  Q --> X
  X --> O[Output inspection and DLP]
  O --> L[Immutable-style audit event]
```

Agents are application identities, not human users. They can only use explicit
scopes attached to their own credentials. Tool descriptions, retrieved context,
tool arguments and tool results are untrusted data. Unknown tools, malformed
arguments, disabled agents and missing permissions are denied by default.
