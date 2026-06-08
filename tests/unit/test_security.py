from support_copilot.core.config import Settings
from support_copilot.core.security import create_access_token, decode_access_token


def test_jwt_round_trip():
    settings = Settings(environment="test", jwt_secret_key="local-development-secret-key-with-32-bytes")
    token = create_access_token("agent-123", ["support_agent", "admin"], settings=settings)
    principal = decode_access_token(token, settings=settings)

    assert principal.subject == "agent-123"
    assert "admin" in principal.roles
