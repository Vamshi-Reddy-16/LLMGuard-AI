# v1.6 release verification

This release records a locally verified, offline-first MLOps workflow for
LLMGuard AI. It is a portfolio/research release, not a production deployment
claim.

## Verified gates

- Backend regression suite: 63 tests passed locally.
- Frontend production build: `npm run test` / Vite build passed locally.
- DVC: `dvc status`, `dvc dag`, and `dvc repro -f` completed for the local
  validation, split, and bounded training stages.
- MLflow: two finished local runs are queryable from the file-backed tracking
  store; run identifiers are in `reports/mlflow-runs.json`.
- Semantic inference: pinned `sentence-transformers/all-MiniLM-L6-v2` emitted
  finite, normalized 384-dimensional embeddings on the synthetic fixture.
- Model lifecycle: candidate, validation, activation, challenger comparison and
  rollback behavior are covered by tests and `scripts/mlops_smoke.py`.
- Drift diagnostics: identical, shifted-length and insufficient-sample cases
  were executed with aggregate-only inputs.
- Credential scan and `git diff --check`: clean for tracked source artifacts.

## Not verified in this environment

PostgreSQL server integration, Redis server mode, broker-backed worker recovery,
Docker execution and interactive browser QA remain environment-dependent. The
standard CI workflow does not download model weights or require these services.

## Reproduction

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
make backend-test
make frontend-build
make mlops-health
make mlops-smoke
```

Research-only dependencies and commands are documented in
`requirements-research.txt` and `docs/reproducibility.md`. Keep MLflow stores,
model caches, private inputs and DVC caches outside Git.
