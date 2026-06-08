from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class KnowledgeDocument(BaseModel):
    source_id: str
    title: str
    content: str
    content_type: str = "text/plain"
    metadata: dict[str, Any] = Field(default_factory=dict)


class VectorRecord(BaseModel):
    source_id: str
    title: str
    content: str
    embedding: list[float]
    metadata: dict[str, Any] = Field(default_factory=dict)


class SearchResult(BaseModel):
    source_id: str
    title: str
    content: str
    score: float
    metadata: dict[str, Any] = Field(default_factory=dict)


class LLMProvider(ABC):
    @abstractmethod
    async def generate_completion(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.0,
    ) -> str:  # pragma: no cover
        raise NotImplementedError


class EmbeddingProvider(ABC):
    @abstractmethod
    def embed_text(self, text: str) -> list[float]:  # pragma: no cover
        raise NotImplementedError


class VectorStore(ABC):
    @abstractmethod
    def upsert_documents(self, records: list[VectorRecord]) -> None:  # pragma: no cover
        raise NotImplementedError

    @abstractmethod
    def similarity_search(
        self,
        query: str,
        embedding: list[float],
        limit: int = 5,
        metadata_filter: dict[str, Any] | None = None,
    ) -> list[SearchResult]:  # pragma: no cover
        raise NotImplementedError

    @abstractmethod
    def document_count(self) -> int:  # pragma: no cover
        raise NotImplementedError


class EnterpriseToolClient(ABC):
    @abstractmethod
    def healthcheck(self) -> str:  # pragma: no cover
        raise NotImplementedError


def detect_content_type(path: Path) -> str:
    suffix = path.suffix.lower()
    return {
        ".pdf": "application/pdf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".html": "text/html",
        ".htm": "text/html",
        ".faq": "text/faq",
        ".txt": "text/plain",
    }.get(suffix, "text/plain")
