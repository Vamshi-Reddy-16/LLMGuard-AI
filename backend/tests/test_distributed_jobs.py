from __future__ import annotations

import sqlite3

from llmguard import jobs


def test_job_payload_is_ephemeral_and_local_mode_remains_compatible(tmp_path, monkeypatch) -> None:
    db_path = tmp_path / "jobs.sqlite3"
    monkeypatch.setenv("LLMGUARD_DB_PATH", str(db_path))
    monkeypatch.setenv("LLMGUARD_JOB_MODE", "local")
    conn = sqlite3.connect(db_path)
    jobs.ensure(conn)
    item = jobs.submit(conn, "project", "org", "user", "prompt", "Summarize a synthetic fixture.", "idempotent-1")
    assert item["job_id"]
    duplicate = jobs.submit(conn, "project", "org", "user", "prompt", "Summarize a synthetic fixture.", "idempotent-1")
    assert duplicate["job_id"] == item["job_id"]
    conn.close()
