# Phase 16 technical-debt register

| Item | Status | Verification/blocker | Priority |
|---|---|---|---|
| MiniLM weights | Provider exists; weights unavailable | Optional dependency/cache not installed | Medium |
| Embedding classifier | Not measured | Requires explicit model acquisition | Medium |
| Transformer fine-tuning | Not run | Bounded compute budget and no training artifacts | Low |
| Row-level benchmark predictions | Partial | Aggregate historical report lacks rows | High |
| DVC | Not installed | Must be verified locally before claiming pipeline | Medium |
| MLflow | Not installed | Local tracking backend not available yet | High |
| PostgreSQL/Redis | Unverified | Services unavailable in workspace | Medium |
| Broker workers | Local executor only | No broker service configured | Medium |
| Docker/browser QA | Unverified | Tooling unavailable | Low |

The highest-value Phase 16 work is local experiment tracking, safe model
promotion/rollback, row-level benchmark infrastructure and privacy-preserving
drift calculations. Unavailable dependencies are reported explicitly.
