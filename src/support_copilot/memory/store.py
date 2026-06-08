from __future__ import annotations

from collections import defaultdict
from typing import Any

from support_copilot.models.schemas import ChatMessage


class InMemorySessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, dict[str, Any]] = defaultdict(dict)

    async def get(self, session_id: str) -> dict[str, Any]:
        return self._sessions.get(session_id, {})

    async def set(self, session_id: str, payload: dict[str, Any]) -> None:
        self._sessions[session_id] = payload


class InMemoryConversationStore:
    def __init__(self) -> None:
        self._messages: dict[str, list[ChatMessage]] = defaultdict(list)

    async def append(self, conversation_id: str, message: ChatMessage) -> None:
        self._messages[conversation_id].append(message)

    async def get_messages(self, conversation_id: str) -> list[ChatMessage]:
        return list(self._messages.get(conversation_id, []))


class InMemoryCustomerHistoryStore:
    def __init__(self) -> None:
        self._history: dict[str, list[str]] = defaultdict(list)

    async def record_event(self, customer_id: str, event: str) -> None:
        self._history[customer_id].append(event)

    async def get_history(self, customer_id: str) -> list[str]:
        return list(self._history.get(customer_id, []))
