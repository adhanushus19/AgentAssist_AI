from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from support_copilot.api.deps import get_rate_limiter, get_service
from support_copilot.core.config import Settings
from support_copilot.core.security import create_access_token
from support_copilot.main import create_app
from support_copilot.services.copilot import SupportCopilotService


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        environment="test",
        vector_store_provider="in_memory",
        seed_demo_knowledge=True,
        enable_tracing=False,
        rate_limit_requests=1000,
        jwt_secret_key="local-development-secret-key-with-32-bytes",
    )


@pytest.fixture
def service(test_settings: Settings) -> SupportCopilotService:
    return SupportCopilotService(test_settings)


@pytest.fixture
def app(service: SupportCopilotService):
    get_rate_limiter.cache_clear()
    get_service.cache_clear()
    app = create_app()
    app.state.service = service
    app.dependency_overrides[get_service] = lambda: service
    yield app
    app.dependency_overrides.clear()


@pytest.fixture
def client(app) -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(test_settings: Settings) -> dict[str, str]:
    token = create_access_token("agent-001", ["support_agent"], settings=test_settings)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def viewer_headers(test_settings: Settings) -> dict[str, str]:
    token = create_access_token("viewer-001", ["viewer"], settings=test_settings)
    return {"Authorization": f"Bearer {token}"}
