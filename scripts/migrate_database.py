"""Safely copy a local SQLite database to another SQLite file.

This is deliberately conservative: it never mutates the source, refuses to
overwrite a destination, validates table counts and records a JSON report.
PostgreSQL transfer is reported as unsupported until the psycopg/Alembic
deployment path is explicitly enabled and integration-tested.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def table_counts(connection: sqlite3.Connection) -> dict[str, int]:
    names = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    return {name: int(connection.execute(f' SELECT COUNT(*) FROM "{name}"').fetchone()[0]) for name in names}


def migrate(source: Path, destination: Path, dry_run: bool = False) -> dict:
    if not source.exists():
        raise FileNotFoundError(source)
    if destination.exists() and not dry_run:
        raise FileExistsError(f"destination already exists: {destination}")
    with sqlite3.connect(f"file:{source}?mode=ro", uri=True) as src:
        before = table_counts(src)
        report = {"source": str(source), "destination": str(destination), "dry_run": dry_run, "started_at": datetime.now(timezone.utc).isoformat(), "source_counts": before, "status": "validated"}
        if dry_run:
            return report
        with sqlite3.connect(destination) as dst:
            src.backup(dst)
            dst.execute("PRAGMA foreign_keys=ON")
            dst_counts = table_counts(dst)
            if before != dst_counts:
                raise RuntimeError(f"record count mismatch: source={before}, destination={dst_counts}")
            violations = dst.execute("PRAGMA foreign_key_check").fetchall()
            if violations:
                raise RuntimeError(f"foreign key violations: {len(violations)}")
        report.update({"destination_counts": dst_counts, "foreign_key_violations": 0, "status": "completed", "completed_at": datetime.now(timezone.utc).isoformat()})
        return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = migrate(args.source, args.destination, args.dry_run)
    rendered = json.dumps(result, indent=2)
    print(rendered)
    if args.report:
        args.report.write_text(rendered + "\n", encoding="utf-8")
