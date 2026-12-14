import time
from collections import defaultdict, deque

from fastapi import Request

from app.core.config import get_settings
from app.core.exceptions import AppError


class SlidingWindowRateLimiter:
    """In-memory per-client sliding window rate limiter."""

    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        bucket = self._hits[key]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= max_requests:
            raise AppError(
                "RATE_LIMIT_EXCEEDED",
                "Too many requests. Please slow down and try again shortly.",
                status_code=429,
            )
        bucket.append(now)

    def reset(self) -> None:
        self._hits.clear()


rate_limiter = SlidingWindowRateLimiter()


async def rate_limit_dependency(request: Request) -> None:
    """FastAPI dependency enforcing per-IP request limits."""
    settings = get_settings()
    if settings.app_env == "test":
        return
    client_host = request.client.host if request.client else "unknown"
    key = f"{client_host}:{request.url.path}"
    rate_limiter.check(key, settings.rate_limit_requests, settings.rate_limit_window_seconds)
