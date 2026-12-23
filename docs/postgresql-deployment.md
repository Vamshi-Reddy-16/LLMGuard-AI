# PostgreSQL deployment

The application’s verified runtime repositories still use SQLite through
`llmguard.api.db()`. `backend/llmguard/database.py` provides a SQLAlchemy engine
and health boundary, but this is not presented as a completed migration of all
application tables. Phase 17 adds a disposable PostgreSQL integration test that
verifies driver connectivity, transactional rollback and tenant-labelled fixture
queries in service-backed CI.

Run the test against a disposable database:

```bash
pip install -r requirements-integration.txt
DATABASE_URL='postgresql+psycopg://llmguard:local-only@127.0.0.1:5432/llmguard' \
  PYTHONPATH=backend pytest -q backend/tests/integration/test_postgresql.py
```

Before using PostgreSQL for application traffic, migrate every repository and
schema initializer, run all tenant-isolation and approval/job transaction tests
against the service, and execute migrations against a backup copy only. Never
point this fixture test at a production database.
