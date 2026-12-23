from __future__ import annotations

import os

import pytest

from llmguard.broker import RedisJobBroker
from llmguard.infra import RedisRateLimiter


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
