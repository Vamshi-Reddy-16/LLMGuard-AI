"""Tenant-scoped asynchronous security jobs.

The default worker is a bounded local executor. It keeps raw input in process
memory for the duration of a job and persists only metadata and sanitized
results. A broker-backed worker can replace the executor without changing the
job state contract.
"""
from __future__ import annotations

import json, sqlite3, threading, uuid, os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any

from .ensemble import analyze

STATES = {"queued", "running", "completed", "failed", "cancelled", "retrying"}
TRANSITIONS = {"queued": {"running", "cancelled", "failed"}, "running": {"completed", "failed", "retrying", "cancelled"}, "retrying": {"running", "failed", "cancelled"}, "completed": set(), "failed": {"retrying"}, "cancelled": set()}
_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="llmguard-job")
_futures: dict[str, Any] = {}
_lock = threading.Lock()

def now() -> str: return datetime.now(timezone.utc).isoformat()

def ensure(conn: sqlite3.Connection) -> None:
    conn.execute("""CREATE TABLE IF NOT EXISTS jobs (
        job_id TEXT PRIMARY KEY, organization_id TEXT, project_id TEXT NOT NULL,
        creator_id TEXT, job_type TEXT NOT NULL, status TEXT NOT NULL,
        progress INTEGER NOT NULL DEFAULT 0, submitted_at TEXT NOT NULL,
        started_at TEXT, completed_at TEXT, retry_count INTEGER NOT NULL DEFAULT 0,
        idempotency_key TEXT, input_sha256 TEXT, result TEXT, failure_detail TEXT,
        UNIQUE(project_id, idempotency_key))""")
    conn.execute("CREATE TABLE IF NOT EXISTS job_payloads(job_id TEXT PRIMARY KEY, payload TEXT NOT NULL, created_at TEXT NOT NULL)")
    conn.commit()

def _transition(conn: sqlite3.Connection, job_id: str, status: str, **fields: Any) -> None:
    row = conn.execute("SELECT status FROM jobs WHERE job_id=?", (job_id,)).fetchone()
    if not row or status not in TRANSITIONS.get(row[0], set()): raise ValueError(f"invalid job transition {row[0] if row else 'missing'} -> {status}")
    assignments = ["status=?"]; values: list[Any] = [status]
    for key, value in fields.items(): assignments.append(f"{key}=?"); values.append(value)
    values.append(job_id); conn.execute(f"UPDATE jobs SET {', '.join(assignments)} WHERE job_id=?", values); conn.commit()

def _run(job_id: str, text: str) -> None:
    conn = sqlite3.connect(os.getenv("LLMGUARD_DB_PATH", "llmguard.sqlite3"))
    try:
        _transition(conn, job_id, "running", started_at=now(), progress=10)
        result = analyze(text)
        _transition(conn, job_id, "completed", completed_at=now(), progress=100, result=json.dumps(result))
        conn.execute("DELETE FROM job_payloads WHERE job_id=?", (job_id,)); conn.commit()
    except Exception as exc:
        try: _transition(conn, job_id, "failed", completed_at=now(), failure_detail=type(exc).__name__, progress=100)
        except ValueError: pass
    finally: conn.close()

def submit(conn: sqlite3.Connection, project_id: str, organization_id: str | None, creator_id: str | None, job_type: str, text: str, idempotency_key: str | None = None) -> dict:
    if job_type not in {"prompt", "batch", "document", "rag_context", "report", "benchmark"}: raise ValueError("unsupported job type")
    if not isinstance(text, str) or not text.strip() or len(text) > 100_000: raise ValueError("job input must be 1-100000 characters")
    import hashlib
    if idempotency_key:
        existing = conn.execute("SELECT * FROM jobs WHERE project_id=? AND idempotency_key=?", (project_id, idempotency_key)).fetchone()
        if existing: return get(conn, existing[0])
    job_id = str(uuid.uuid4())
    digest = hashlib.sha256(text.encode()).hexdigest()
    conn.execute("INSERT INTO jobs(job_id,organization_id,project_id,creator_id,job_type,status,submitted_at,idempotency_key,input_sha256) VALUES(?,?,?,?,?,?,?,?,?)", (job_id,organization_id,project_id,creator_id,job_type,"queued",now(),idempotency_key,digest))
    conn.execute("INSERT INTO job_payloads(job_id,payload,created_at) VALUES(?,?,?)", (job_id, text, now()))
    conn.commit()
    if os.getenv("LLMGUARD_JOB_MODE", "local").lower() == "redis":
        try:
            from .broker import RedisJobBroker
            RedisJobBroker().publish(job_id=job_id, organization_id=organization_id, project_id=project_id, job_type=job_type, input_sha256=digest)
        except Exception as exc:
            _transition(conn, job_id, "failed", completed_at=now(), failure_detail=type(exc).__name__, progress=100)
    else:
        _futures[job_id] = _executor.submit(_run, job_id, text)
    return get(conn, job_id)

def get(conn: sqlite3.Connection, job_id: str) -> dict | None:
    row = conn.execute("SELECT job_id,organization_id,project_id,creator_id,job_type,status,progress,submitted_at,started_at,completed_at,retry_count,result,failure_detail FROM jobs WHERE job_id=?", (job_id,)).fetchone()
    if not row: return None
    keys = ("job_id","organization_id","project_id","creator_id","job_type","status","progress","submitted_at","started_at","completed_at","retry_count","result","failure_detail")
    item = dict(zip(keys,row)); item["result"] = json.loads(item["result"]) if item["result"] else None; return item

def list_jobs(conn: sqlite3.Connection, project_ids: list[str], limit: int = 100) -> list[dict]:
    if not project_ids: return []
    marks = ",".join("?" for _ in project_ids); rows = conn.execute(f"SELECT job_id FROM jobs WHERE project_id IN ({marks}) ORDER BY submitted_at DESC LIMIT ?", [*project_ids, max(1,min(limit,100))]).fetchall()
    return [get(conn, row[0]) for row in rows]

def cancel(conn: sqlite3.Connection, job_id: str) -> dict:
    item = get(conn, job_id)
    if not item: raise KeyError("job not found")
    if item["status"] not in {"queued", "running", "retrying"}: raise ValueError("job cannot be cancelled in its current state")
    _transition(conn, job_id, "cancelled", completed_at=now()); future = _futures.get(job_id)
    if future: future.cancel()
    return get(conn, job_id)


def payload(conn: sqlite3.Connection, job_id: str) -> str | None:
    row = conn.execute("SELECT payload FROM job_payloads WHERE job_id=?", (job_id,)).fetchone()
    return row[0] if row else None


def remove_payload(conn: sqlite3.Connection, job_id: str) -> None:
    conn.execute("DELETE FROM job_payloads WHERE job_id=?", (job_id,)); conn.commit()
