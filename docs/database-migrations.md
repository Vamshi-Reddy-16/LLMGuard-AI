# Database migrations

The current local SQLite migration is additive and runs transactionally at application initialization. It creates identity, session, organization, membership, invitation and audit tables, adds `projects.organization_id`, `project_api_keys.created_by`, `scans.project_id`, and adds review project metadata where absent. Existing records are preserved; legacy projects remain unowned rather than being silently assigned to a new user.

Before migration, stop the service and copy the SQLite file. Rollback is restore-from-backup because this prototype does not yet ship a reversible migration runner. Production deployments need a versioned migration tool, schema checks, backups and tested rollback procedures.
# Database migrations and transfer

The default offline store is SQLite. `backend/llmguard/database.py` exposes a
SQLAlchemy 2.x engine boundary and reports the configured engine safely. The
existing SQLite repositories remain the compatibility store while the
PostgreSQL schema is being validated; SQLite tests must not be described as
PostgreSQL verification.

## Safe local transfer

Preview a transfer without changing either database:

```bash
PYTHONPATH=backend .venv/bin/python scripts/migrate_database.py \
  --source llmguard.sqlite3 --destination /tmp/llmguard-copy.sqlite3 --dry-run
```

To execute, the destination must not already exist:

```bash
PYTHONPATH=backend .venv/bin/python scripts/migrate_database.py \
  --source llmguard.sqlite3 --destination /tmp/llmguard-copy.sqlite3 \
  --report /tmp/llmguard-migration.json
```

The source is opened read-only, copied with SQLite's backup API, checked for
record-count preservation and checked with `PRAGMA foreign_key_check`. There is
no automatic legacy-tenant assignment and no destructive in-place migration.

## PostgreSQL status

Set `DATABASE_URL` to a PostgreSQL URL only after installing the optional
`psycopg[binary]` driver and running a PostgreSQL integration environment. The
current repository reports PostgreSQL health accurately but does not claim a
full PostgreSQL repository migration has been verified on this machine.
