from __future__ import annotations

import importlib.util
import sqlite3
from pathlib import Path


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def test_sqlite_backup_and_read_only_verification(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    destination = tmp_path / "backup.sqlite3"
    with sqlite3.connect(source) as conn:
        conn.execute("CREATE TABLE records(id TEXT PRIMARY KEY, value TEXT NOT NULL)")
        conn.execute("INSERT INTO records VALUES ('one', 'synthetic')")
    backup = _load("backup_database", "scripts/backup_database.py")
    verify = _load("verify_backup", "scripts/verify_backup.py")
    result = backup.backup(source, destination)
    assert result["integrity"] == "ok"
    checked = verify.verify(destination)
    assert checked["foreign_key_violations"] == 0
    with sqlite3.connect(destination) as conn:
        assert conn.execute("SELECT value FROM records").fetchone()[0] == "synthetic"
