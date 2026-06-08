from __future__ import annotations

from collections import defaultdict, deque
from time import time

from fastapi import HTTPException, Request, status

from support_copilot.core.config import Settings, get_settings


class InMemoryRateLimiter:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def enforce(self, request: Request, subject: str) -> None:
        window = self.settings.rate_limit_window_seconds
        limit = self.settings.rate_limit_requests
        key = f"{subject}:{request.url.path}"
        bucket = self._buckets[key]
        now = time()
        while bucket and now - bucket[0] > window:
            bucket.popleft()
        if len(bucket) >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded.",
            )
        bucket.append(now)
