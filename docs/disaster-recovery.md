# Disaster recovery

The verified local recovery path is SQLite backup plus read-only integrity and
foreign-key checks:

```bash
PYTHONPATH=backend .venv/bin/python scripts/backup_database.py \
  --source llmguard.sqlite3 --destination backups/llmguard-$(date +%Y%m%d-%H%M%S).sqlite3
PYTHONPATH=backend .venv/bin/python scripts/verify_backup.py backups/llmguard-<timestamp>.sqlite3
```

The backup script refuses to overwrite an existing destination and leaves the
source unchanged. The test suite exercises restoration to a disposable fixture;
it must not be used to overwrite a live database.

For PostgreSQL deployments, use an operator-controlled `pg_dump --format=custom`
with encrypted destination storage, then restore into a disposable PostgreSQL
instance with `pg_restore --exit-on-error` and run migrations, integrity checks,
tenant-isolation tests and a health check. Retain backups according to the
approved policy and protect them as sensitive data.

No recovery time or recovery point objective is guaranteed by this portfolio
prototype; measure them on the chosen deployment before making an operational
commitment.
