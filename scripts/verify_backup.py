"""Verify a SQLite backup without modifying it."""
from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path


def verify(path: Path) -> dict[str, object]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as conn:
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        foreign_keys = conn.execute("PRAGMA foreign_key_check").fetchall()
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    result = {"backup": str(path), "integrity": integrity, "foreign_key_violations": len(foreign_keys), "tables": [row[0] for row in tables]}
    if integrity != "ok" or foreign_keys:
        raise RuntimeError(json.dumps(result))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("backup", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.backup), indent=2))


if __name__ == "__main__":
    main()
