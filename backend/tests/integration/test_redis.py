from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pytest

from llmguard.broker import RedisJobBroker
from llmguard.infra import RedisRateLimiter
from llmguard import jobs
from llmguard.distributed_worker import DistributedWorker


pytestmark = pytest.mark.skipif(not os.getenv("REDIS_URL"), reason="REDIS_URL is not configured")


def test_redis_metadata_queue_heartbeat_and_atomic_limit() -> None:
    broker = RedisJobBroker(os.environ["REDIS_URL"])
    broker.client.delete(broker.queue_key)
    envelope = broker.publish(job_id="job-fixture", organization_id="org-a", project_id="project-a", job_type="prompt", input_sha256="digest")
    assert envelope.input_sha256 == "digest"
    claimed = broker.claim(timeout=1)
    assert claimed == envelope
    broker.heartbeat("worker-fixture", ttl=10)
    assert broker.worker_ready("worker-fixture")
    limiter = RedisRateLimiter(broker.client, limit=2, window_seconds=30)
    assert limiter.allow("org-a:project-a") is True
    assert limiter.allow("org-a:project-a") is True
    assert limiter.allow("org-a:project-a") is False


def test_api_style_submission_is_consumed_by_independent_worker(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("REDIS_URL", os.environ["REDIS_URL"])
    monkeypatch.setenv("LLMGUARD_JOB_MODE", "redis")
    db_path = tmp_path / "jobs.sqlite3"
    monkeypatch.setenv("LLMGUARD_DB_PATH", str(db_path))
    conn = sqlite3.connect(db_path)
    jobs.ensure(conn)
    broker = RedisJobBroker(os.environ["REDIS_URL"])
    broker.client.delete(broker.queue_key)
    item = jobs.submit(conn, "project-a", "org-a", "user-a", "prompt", "Summarize this synthetic fixture.", "integration-job")
    conn.close()
    result = DistributedWorker(broker).process_one(timeout=2)
    assert result == {"job_id": item["job_id"], "status": "completed"}
    check = sqlite3.connect(db_path)
    final = jobs.get(check, item["job_id"])
    assert final and final["status"] == "completed" and final["result"]
    assert jobs.payload(check, item["job_id"]) is None
    check.close()
