# Interview question bank

## Machine learning

- Why use TF-IDF before a transformer? Explain speed, transparency and a
  reproducible baseline.
- Why are accuracy and F1 insufficient? Discuss class imbalance, FPR/FNR and
  calibration.
- How was leakage addressed? Explain grouped splits and untouched external
  evaluation.
- What does the DeBERTa result mean? It is a measured benchmark result, not a
  production security guarantee.

## Architecture and security

- What happens if Redis fails? The local executor remains the fallback; no
  authorization decision is weakened.
- How is tenant isolation enforced? Server-side membership and project checks,
  not frontend IDs.
- Can a model authorize a tool? No. Tool registry, scopes, schema and approval
  rules are deterministic.
- What does MCP support? A verified local stdio subset with safe fixtures, not
  universal server interoperability.

## MLOps

- What is promoted? Only a validated, integrity-checked model candidate through
  an explicit lifecycle transition.
- Why monitor drift? To identify distribution changes for human investigation;
  unlabeled drift alone does not prove model failure.
