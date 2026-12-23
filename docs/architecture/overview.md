# High-level architecture

```mermaid
flowchart LR
  U[Developer or application] --> UI[React/Vite frontend]
  UI --> API[FastAPI gateway]
  API --> AUTH[Sessions, credentials, RBAC]
  API --> POL[Deterministic policy engine]
  POL --> DET[Rules, TF-IDF, DeBERTa]
  API --> DB[(SQLite verified local persistence)]
  API -. optional .-> PG[(PostgreSQL boundary)]
  API -. optional .-> REDIS[(Redis broker/cache)]
  REDIS -.-> W[Bounded job worker]
  W --> DB
```

Prompts, documents, retrieved passages and tool metadata are untrusted data.
Detection produces advisory evidence; policy, authorization and approval remain
deterministic application controls.
