# MLOps architecture

```mermaid
flowchart LR
 D[Versioned dataset manifest] --> V[Validation and group split]
 V --> T[Bounded training experiment]
 T --> E[Evaluation and artifacts]
 E --> G[Validation gates]
 G --> R[Candidate registry]
 R --> A[Explicit approved activation]
 A --> M[Monitoring aggregates]
 M --> C[Champion/challenger and rollback]
```

Research artifacts are immutable files under `reports/`; experiment metadata
is tenant-scoped in the existing SQLite store. Model activation is separate
from agent/tool permissions. A candidate never becomes active automatically.
