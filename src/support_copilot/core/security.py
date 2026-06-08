from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from support_copilot.core.config import Settings, get_settings

bearer_scheme = HTTPBearer(auto_error=False)


class Principal(BaseModel):
    subject: str
    roles: list[str] = Field(default_factory=list)
    issued_at: datetime
    expires_at: datetime


def create_access_token(
    subject: str,
    roles: list[str],
    settings: Settings | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    active_settings = settings or get_settings()
    issued_at = datetime.now(UTC)
    expiry = issued_at + (expires_delta or timedelta(minutes=active_settings.access_token_expiry_minutes))
    payload: dict[str, Any] = {
        "sub": subject,
        "roles": roles,
        "iat": int(issued_at.timestamp()),
        "exp": int(expiry.timestamp()),
    }
    return jwt.encode(payload, active_settings.jwt_secret_key, algorithm=active_settings.jwt_algorithm)


def decode_access_token(token: str, settings: Settings | None = None) -> Principal:
    active_settings = settings or get_settings()
    try:
        payload = jwt.decode(
            token,
            active_settings.jwt_secret_key,
            algorithms=[active_settings.jwt_algorithm],
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
        ) from exc

    return Principal(
        subject=payload["sub"],
        roles=list(payload.get("roles", [])),
        issued_at=datetime.fromtimestamp(payload["iat"], tz=UTC),
        expires_at=datetime.fromtimestamp(payload["exp"], tz=UTC),
    )


def get_current_principal(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> Principal:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided.",
        )
    return decode_access_token(credentials.credentials)


def require_roles(*required_roles: str):
    def _role_dependency(
        principal: Annotated[Principal, Depends(get_current_principal)],
    ) -> Principal:
        if required_roles and not set(required_roles).intersection(principal.roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient role privileges.",
            )
        return principal

    return _role_dependency
