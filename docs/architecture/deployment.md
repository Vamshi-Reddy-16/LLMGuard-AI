# Local deployment topology

The verified default is a native SQLite application. The Compose topology adds
PostgreSQL, Redis and workers as optional services, but runtime execution is an
environment-dependent gate.

```mermaid
flowchart LR
  B[Browser] --> F[React/Nginx]
  F --> API[FastAPI]
  API --> DB[(SQLite or optional PostgreSQL)]
  API -. optional .-> R[Redis]
  R -.-> W[Job worker]
```

The AWS design in `docs/aws-deployment.md` is proposed infrastructure only; no
cloud resources have been provisioned.
