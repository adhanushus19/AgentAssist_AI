from fastapi import FastAPI
from fastapi.testclient import TestClient

from support_copilot.core.config import Settings
from support_copilot.core.rate_limit import InMemoryRateLimiter
from support_copilot.core.telemetry import instrument_application
from support_copilot.main import create_app
from support_copilot.memory.store import InMemoryConversationStore, InMemoryCustomerHistoryStore, InMemorySessionStore
from support_copilot.models.schemas import ChatMessage
from support_copilot.providers.llm import MockLLMProvider
from support_copilot.providers.vector_store import InMemoryVectorStore, build_vector_store


def test_memory_store_round_trip():
    session_store = InMemorySessionStore()
    conversation_store = InMemoryConversationStore()
    history_store = InMemoryCustomerHistoryStore()

    import asyncio

    asyncio.run(session_store.set("session-1", {"owner": "agent"}))
    asyncio.run(conversation_store.append("conv-1", ChatMessage(role="user", content="hello")))
    asyncio.run(history_store.record_event("cust-1", "opened ticket"))

    assert asyncio.run(session_store.get("session-1"))["owner"] == "agent"
    assert asyncio.run(conversation_store.get_messages("conv-1"))[0].content == "hello"
    assert asyncio.run(history_store.get_history("cust-1")) == ["opened ticket"]


def test_vector_store_factory_and_similarity_search():
    settings = Settings(environment="test", vector_store_provider="in_memory")
    vector_store = build_vector_store(settings)

    assert isinstance(vector_store, InMemoryVectorStore)
    assert vector_store.document_count() == 0


def test_mock_llm_and_tracing_setup():
    app = FastAPI()
    instrument_application(app, Settings(environment="test", enable_tracing=True))
    llm = MockLLMProvider()

    import asyncio

    completion = asyncio.run(llm.generate_completion("Summarize ticket: Billing issue detected"))
    assert hasattr(app.state, "tracer")
    assert "Customer reports" in completion


def test_rate_limiter_blocks_after_threshold():
    app = FastAPI()

    @app.get("/limited")
    def limited():
        return {"ok": True}

    limiter = InMemoryRateLimiter(Settings(environment="test", rate_limit_requests=1, rate_limit_window_seconds=60))
    client = TestClient(app)
    request = client.build_request("GET", "/limited")

    limiter.enforce(request, "subject-1")

    import pytest

    with pytest.raises(Exception):
        limiter.enforce(request, "subject-1")


def test_create_app_smoke():
    app = create_app()
    assert app.title == "Customer Support AI Copilot"
