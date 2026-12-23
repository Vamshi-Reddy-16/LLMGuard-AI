"""Optional Redis cache and bounded local rate limiting.

Redis is an optimization and coordination dependency, never an authorization
source. When it is unavailable, the cache misses and the bounded process-local
limiter remains conservative.
"""
from __future__ import annotations

import os, time, threading
from collections import defaultdict, deque
from typing import Any

try:
    import redis
except ImportError:  # optional infrastructure dependency
    redis = None


class ScopedCache:
    def __init__(self) -> None:
        self._local: dict[str, tuple[float, str]] = {}
        self._lock = threading.Lock()
        self._redis = None
        url = os.getenv("REDIS_URL")
        if url and redis is not None:
            try:
                self._redis = redis.Redis.from_url(url, socket_connect_timeout=0.5, socket_timeout=0.5, decode_responses=True)
                self._redis.ping()
            except Exception:
                self._redis = None

    @property
    def available(self) -> bool:
        return self._redis is not None

    def get(self, key: str) -> str | None:
        if self._redis:
            try: return self._redis.get(key)
            except Exception: return None
        with self._lock:
            item = self._local.get(key)
            if not item or item[0] <= time.time():
                self._local.pop(key, None); return None
            return item[1]

    def set(self, key: str, value: str, ttl: int = 60) -> None:
        if self._redis:
            try: self._redis.setex(key, ttl, value); return
            except Exception: pass
        with self._lock: self._local[key] = (time.time() + max(1, ttl), value)

    def delete(self, key: str) -> None:
        if self._redis:
            try: self._redis.delete(key); return
            except Exception: pass
        with self._lock: self._local.pop(key, None)


class RateLimiter:
    def __init__(self, limit: int = 60, window_seconds: int = 60) -> None:
        self.limit, self.window = limit, window_seconds
        self._events: defaultdict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            events = self._events[key]
            while events and now - events[0] >= self.window: events.popleft()
            if len(events) >= self.limit: return False
            events.append(now)
            return True


class RedisRateLimiter:
    """Atomic fixed-window limiter; failures are explicit and never authorize."""

    def __init__(self, client: Any, limit: int = 120, window_seconds: int = 60) -> None:
        self.client, self.limit, self.window = client, limit, window_seconds

    def allow(self, key: str) -> bool:
        bucket = f"llmguard:ratelimit:{key}:{int(time.time() // self.window)}"
        try:
            count = int(self.client.incr(bucket))
            if count == 1:
                self.client.expire(bucket, self.window + 1)
            return count <= self.limit
        except Exception:
            return False


cache = ScopedCache()
rate_limiter = RateLimiter(int(os.getenv("LLMGUARD_RATE_LIMIT", "120")), int(os.getenv("LLMGUARD_RATE_WINDOW", "60")))


def status() -> dict[str, Any]:
    return {"redis": {"configured": bool(os.getenv("REDIS_URL")), "available": cache.available, "mode": "redis" if cache.available else "local-fallback"}, "rate_limit": {"limit": rate_limiter.limit, "window_seconds": rate_limiter.window}}
