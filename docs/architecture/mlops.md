# ML and MLOps lifecycle

```mermaid
flowchart LR
  DATA[Versioned dataset] --> SPLIT[Leakage-aware split]
  SPLIT --> TRAIN[Bounded training]
  TRAIN --> EVAL[Evaluation and calibration]
  EVAL --> REG[Model registry candidate]
  REG --> GATE[Validation gates]
  GATE --> ACTIVE[Explicit active version]
  ACTIVE --> MON[Aggregate monitoring and drift diagnostics]
```

Research reports and production-style operational telemetry are kept separate.
Promotion and rollback are explicit lifecycle operations.
