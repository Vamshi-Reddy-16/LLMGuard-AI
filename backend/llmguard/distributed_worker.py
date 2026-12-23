"""Redis-backed worker for the explicit distributed job mode."""
from __future__ import annotations

import json
import os
import sqlite3
import time

from . import jobs
from .broker import RedisJobBroker
from .ensemble import analyze


class DistributedWorker:
    def __init__(self, broker: RedisJobBroker | None = None) -> None:
        self.broker = broker or RedisJobBroker()
        self.worker_id = os.getenv("LLMGUARD_WORKER_ID", f"worker-{os.getpid()}")

    def process_one(self, timeout: int = 1) -> dict | None:
        envelope = self.broker.claim(timeout=timeout)
        if envelope is None:
            return None
        conn = sqlite3.connect(os.getenv("LLMGUARD_DB_PATH", "llmguard.sqlite3"))
        try:
            item = jobs.get(conn, envelope.job_id)
            if not item or item["status"] != "queued":
                return {"job_id": envelope.job_id, "status": "ignored"}
            payload = jobs.payload(conn, envelope.job_id)
            if payload is None:
                jobs._transition(conn, envelope.job_id, "failed", completed_at=jobs.now(), failure_detail="missing_payload", progress=100)
                return {"job_id": envelope.job_id, "status": "failed"}
            jobs._transition(conn, envelope.job_id, "running", started_at=jobs.now(), progress=10)
            result = analyze(payload)
            jobs._transition(conn, envelope.job_id, "completed", completed_at=jobs.now(), progress=100, result=json.dumps(result))
            jobs.remove_payload(conn, envelope.job_id)
            return {"job_id": envelope.job_id, "status": "completed"}
        except Exception as exc:
            try:
                jobs._transition(conn, envelope.job_id, "failed", completed_at=jobs.now(), failure_detail=type(exc).__name__, progress=100)
            except Exception:
                pass
            return {"job_id": envelope.job_id, "status": "failed", "failure": type(exc).__name__}
        finally:
            conn.close()

    def run_forever(self) -> None:
        while True:
            self.broker.heartbeat(self.worker_id)
            self.process_one(timeout=5)


if __name__ == "__main__":
    DistributedWorker().run_forever()
