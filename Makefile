backend-test:
	PYTHONPATH=backend .venv/bin/python -m pytest -q
frontend-build:
	cd frontend && npm run test
train:
	PYTHONPATH=backend .venv/bin/python -m llmguard.cli train
evaluate-offline:
	PYTHONPATH=backend .venv/bin/python -m llmguard.evaluation
health:
	PYTHONPATH=backend .venv/bin/python scripts/healthcheck.py
database-health:
	PYTHONPATH=backend .venv/bin/python scripts/database_health.py
performance:
	PYTHONPATH=backend .venv/bin/python -m llmguard.performance
runtime-smoke:
	PYTHONPATH=backend .venv/bin/python scripts/runtime_smoke.py
start-backend:
	PYTHONPATH=backend .venv/bin/uvicorn llmguard.api:app --reload
start-frontend:
	cd frontend && npm run dev
