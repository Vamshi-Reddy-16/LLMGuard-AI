"""Report the local schema inventory without exposing private values."""
from __future__ import annotations

import sqlite3
from pathlib import Path


def inspect(path: Path) -> dict:
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as conn:
        tables = [row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        return {"path": str(path), "tables": tables, "table_count": len(tables)}


if __name__ == "__main__":
    print(inspect(Path("llmguard.sqlite3")))
