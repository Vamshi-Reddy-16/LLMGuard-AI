# Detection pipeline

```mermaid
flowchart LR
  I[Input] --> V[Size and schema validation]
  V --> R[Rule evidence]
  V --> C[Classical TF-IDF model]
  V --> T[Optional cached transformer]
  R --> E[Ensemble and calibration]
  C --> E
  T --> E
  E --> X[Sanitized explanation]
  X --> P[Policy recommendation]
```

The model score never grants a tool permission or changes a user's role.
