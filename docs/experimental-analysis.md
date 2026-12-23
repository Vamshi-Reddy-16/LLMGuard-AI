# Experimental analysis

Phase 15 keeps historical benchmark metrics separate from newly measured local
fixtures. Ablation and statistical scripts never invent missing model rows or
significance tests: unavailable row-level predictions produce explicit
`not_run`/omitted fields. This prevents a stored aggregate report from being
misrepresented as paired statistical evidence.
