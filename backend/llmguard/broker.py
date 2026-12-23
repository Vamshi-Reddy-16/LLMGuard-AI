"""Small Redis list broker contract for safe job metadata.

This module deliberately carries identifiers and digests only. The current API
continues to use its bounded local executor until the persistence layer is
migrated to a shared database and an outbox/reconciliation path is enabled.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass

try:
    import redis
except ImportError:  # optional service dependency
    redis = None


@dataclass(frozen=True)
class JobEnvelope:
    job_id: str
    organization_id: str | None
    project_id: str
    job_type: str
    input_sha256: str
    submitted_at: float


class RedisJobBroker:
    queue_key = "llmguard:jobs:v1"

    def __init__(self, url: str | None = None) -> None:
        if redis is None:
            raise RuntimeError("redis package is not installed")
        target = url or os.getenv("REDIS_URL")
        if not target:
            raise RuntimeError("REDIS_URL is not configured")
        # BLPOP may block for up to 30 seconds; a one-second read timeout makes
        # an idle healthy worker look failed and causes needless reconnects.
        self.client = redis.Redis.from_url(target, decode_responses=True, socket_connect_timeout=1, socket_timeout=35)
        self.client.ping()

    def publish(self, *, job_id: str, organization_id: str | None, project_id: str, job_type: str, input_sha256: str) -> JobEnvelope:
        envelope = JobEnvelope(job_id, organization_id, project_id, job_type, input_sha256, time.time())
        self.client.rpush(self.queue_key, json.dumps(asdict(envelope), sort_keys=True))
        return envelope

    def claim(self, timeout: int = 1) -> JobEnvelope | None:
        item = self.client.blpop(self.queue_key, timeout=max(0, min(timeout, 30)))
        if not item:
            return None
        payload = json.loads(item[1])
        return JobEnvelope(**payload)

    def heartbeat(self, worker_id: str, ttl: int = 30) -> None:
        self.client.setex(f"llmguard:worker:{worker_id}", max(1, min(ttl, 300)), "ready")

    def worker_ready(self, worker_id: str) -> bool:
        return bool(self.client.exists(f"llmguard:worker:{worker_id}"))
