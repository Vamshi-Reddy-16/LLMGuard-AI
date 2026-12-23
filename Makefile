backend-test:
	PYTHONPATH=backend .venv/bin/python -m pytest -q
setup:
	python3 scripts/setup_dev.py
doctor:
	PYTHONPATH=backend .venv/bin/python scripts/doctor.py
dev:
	@sh -c 'set -e; mkdir -p .llmguard-runtime; PYTHONPATH=backend .venv/bin/uvicorn llmguard.api:app --host 127.0.0.1 --port 8000 >.llmguard-runtime/backend.log 2>&1 & echo $$! >.llmguard-runtime/backend.pid; (cd frontend && npm run dev -- --host 127.0.0.1 >../.llmguard-runtime/frontend.log 2>&1 & echo $$! >../.llmguard-runtime/frontend.pid); echo "Backend: http://127.0.0.1:8000; frontend: http://127.0.0.1:5173"'
stop:
	@sh -c 'for f in .llmguard-runtime/*.pid; do test -f "$$f" && kill "$$(cat "$$f")" 2>/dev/null || true; done; rm -rf .llmguard-runtime'
test: backend-test frontend-build
demo:
	PYTHONPATH=backend .venv/bin/python scripts/demo_seed.py
frontend-build:
	cd frontend && npm run test
train:
	PYTHONPATH=backend .venv/bin/python -m llmguard.cli train
evaluate-offline:
	PYTHONPATH=backend .venv/bin/python -m llmguard.evaluation
evaluate-agents:
	PYTHONPATH=backend .venv/bin/python scripts/evaluate_agents.py
research-models:
	PYTHONPATH=backend .venv/bin/python scripts/train_research_models.py
train-candidate:
	PYTHONPATH=backend .venv/bin/python scripts/train_candidate.py
health:
	PYTHONPATH=backend .venv/bin/python scripts/healthcheck.py
database-health:
	PYTHONPATH=backend .venv/bin/python scripts/database_health.py
migrate-database:
	PYTHONPATH=backend .venv/bin/python scripts/migrate_database.py --source llmguard.sqlite3 --destination llmguard.migrated.sqlite3 --dry-run
performance:
	PYTHONPATH=backend .venv/bin/python -m llmguard.performance
runtime-smoke:
	PYTHONPATH=backend .venv/bin/python scripts/runtime_smoke.py
jobs-smoke:
	PYTHONPATH=backend .venv/bin/python -c "from llmguard import jobs; print(sorted(jobs.STATES))"
mlops-health:
	PYTHONPATH=backend .venv/bin/python scripts/phase16_baseline.py
mlflow:
	PYTHONPATH=backend .venv/bin/python scripts/run_mlflow_experiments.py
evaluate-drift:
	PYTHONPATH=backend .venv/bin/python scripts/evaluate_drift.py
mlops-smoke:
	PYTHONPATH=backend .venv/bin/python scripts/mlops_smoke.py
infrastructure-audit:
	PYTHONPATH=backend .venv/bin/python scripts/infrastructure_audit.py
backup-database:
	PYTHONPATH=backend .venv/bin/python scripts/backup_database.py --destination backups/llmguard-backup.sqlite3
verify-backup:
	PYTHONPATH=backend .venv/bin/python scripts/verify_backup.py backups/llmguard-backup.sqlite3
start-backend:
	PYTHONPATH=backend .venv/bin/uvicorn llmguard.api:app --reload
start-frontend:
	cd frontend && npm run dev
