# -*- coding: utf-8 -*-
"""Basic production security: rate limiting (two backends -- see
below) and safe error handling (never leak stack traces/keys to the
client)."""
import time, os
from collections import defaultdict, deque


class BaseRateLimiter:
    def allow(self, client_id: str) -> bool:
        raise NotImplementedError


class SlidingWindowRateLimiter(BaseRateLimiter):
    """
    In-memory. Fine for a single-process local-PC deployment (one
    user, one worker). BREAKS SILENTLY for an internet-facing
    deployment running multiple API workers/processes -- each worker
    has its own counter, so the real effective limit becomes
    max_requests * num_workers, not max_requests. Use
    RedisRateLimiter instead once you're running more than one worker
    (the standard setup for handling many simultaneous public users).
    """

    def __init__(self, max_requests: int = 30, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque] = defaultdict(deque)

    def allow(self, client_id: str) -> bool:
        now = time.time()
        q = self._hits[client_id]
        while q and now - q[0] > self.window_seconds:
            q.popleft()
        if len(q) >= self.max_requests:
            return False
        q.append(now)
        return True


class RedisRateLimiter(BaseRateLimiter):
    """
    Production, multi-worker-safe. pip install redis first. Not
    exercised in this sandbox (no Redis server here) -- this is what
    an internet-facing deployment serving many concurrent users should
    actually run, since the limit state is shared across all API
    worker processes instead of being per-process.
    """

    def __init__(self, redis_url: str, max_requests: int = 30, window_seconds: int = 60):
        import redis
        self.client = redis.from_url(redis_url)
        self.max_requests = max_requests
        self.window_seconds = window_seconds

    def allow(self, client_id: str) -> bool:
        key = f"ratelimit:{client_id}"
        now = time.time()
        pipe = self.client.pipeline()
        pipe.zremrangebyscore(key, 0, now - self.window_seconds)
        pipe.zcard(key)
        pipe.zadd(key, {str(now): now})
        pipe.expire(key, self.window_seconds)
        _, count, _, _ = pipe.execute()
        return count < self.max_requests


def get_rate_limiter(backend: str = "memory", **kwargs) -> BaseRateLimiter:
    if backend == "redis":
        return RedisRateLimiter(**kwargs)
    if backend == "memory":
        return SlidingWindowRateLimiter(**kwargs)
    raise ValueError(f"Unknown rate limiter backend: {backend}")


_backend = os.environ.get("RATE_LIMIT_BACKEND", "memory")
_max_requests = int(os.environ.get("RATE_LIMIT_MAX_REQUESTS", 30))
_window_seconds = int(os.environ.get("RATE_LIMIT_WINDOW_SECONDS", 60))

if _backend == "redis":
    rate_limiter = get_rate_limiter("redis", redis_url=os.environ.get("REDIS_URL", "redis://localhost:6379/0"),
                                     max_requests=_max_requests, window_seconds=_window_seconds)
else:
    rate_limiter = get_rate_limiter("memory", max_requests=_max_requests, window_seconds=_window_seconds)


def sanitize_error(exc: Exception) -> str:
    return "An internal error occurred while processing your request."
