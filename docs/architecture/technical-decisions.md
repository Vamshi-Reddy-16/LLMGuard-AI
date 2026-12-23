# Technical design decisions

- **TF-IDF and Linear SVM:** fast, inspectable lexical baselines provide a
  reproducible reference and signed feature contributions on a small fixture.
- **Transformer detector:** the pinned ProtectAI DeBERTa provider adds contextual
  features when its local cache is available; CPU is the validated device.
- **Embeddings:** semantic experiments are optional research artifacts and are
  not silently treated as a production detector.
- **Advisory detection:** scores and rules indicate risk, but they cannot grant
  permissions or prove malicious intent.
- **Deterministic authorization:** registered tools, scopes, schemas, tenants
  and approvals are evaluated independently of model output.
- **Local-first operation:** SQLite and the bounded executor keep the default
  workflow offline and inexpensive; Redis/PostgreSQL are explicit extensions.
- **Background work:** queueing isolates longer operations and gives clients a
  status contract, with at-least-once semantics documented.
- **Provenance and calibration:** dataset revisions, model revisions and
  uncertainty are recorded because benchmark results do not transfer
  automatically to deployment data.
