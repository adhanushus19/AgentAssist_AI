from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Request

from support_copilot.core.rate_limit import InMemoryRateLimiter
from support_copilot.core.security import Principal, get_current_principal
from support_copilot.services.copilot import SupportCopilotService


@lru_cache(maxsize=1)
def get_service() -> SupportCopilotService:
    return SupportCopilotService()


@lru_cache(maxsize=1)
def get_rate_limiter() -> InMemoryRateLimiter:
    return InMemoryRateLimiter()


async def enforce_rate_limit(
    request: Request,
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> Principal:
    limiter = get_rate_limiter()
    limiter.enforce(request, principal.subject)
    return principal
