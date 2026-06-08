from __future__ import annotations

from math import sqrt
from typing import Any

import chromadb

from support_copilot.core.config import Settings, get_settings
from support_copilot.providers.base import SearchResult, VectorRecord, VectorStore


def cosine_similarity(left: list[float], right: list[float]) -> float:
    dot_product = sum(a * b for a, b in zip(left, right, strict=False))
    left_norm = sqrt(sum(a * a for a in left)) or 1.0
    right_norm = sqrt(sum(b * b for b in right)) or 1.0
    return dot_product / (left_norm * right_norm)


class InMemoryVectorStore(VectorStore):
    def __init__(self) -> None:
        self._records: list[VectorRecord] = []

    def upsert_documents(self, records: list[VectorRecord]) -> None:
        for record in records:
            self._records = [item for item in self._records if item.source_id != record.source_id]
            self._records.append(record)

    def similarity_search(
        self,
        query: str,
        embedding: list[float],
        limit: int = 5,
        metadata_filter: dict[str, Any] | None = None,
    ) -> list[SearchResult]:
        del query
        matches: list[SearchResult] = []
        for record in self._records:
            if metadata_filter and any(record.metadata.get(key) != value for key, value in metadata_filter.items()):
                continue
            matches.append(
                SearchResult(
                    source_id=record.source_id,
                    title=record.title,
                    content=record.content,
                    score=cosine_similarity(embedding, record.embedding),
                    metadata=record.metadata,
                )
            )
        return sorted(matches, key=lambda item: item.score, reverse=True)[:limit]

    def document_count(self) -> int:
        return len(self._records)


class ChromaVectorStore(VectorStore):
    def __init__(self, settings: Settings | None = None) -> None:  # pragma: no cover
        active_settings = settings or get_settings()
        self._client = chromadb.Client()
        self._collection = self._client.get_or_create_collection(active_settings.chroma_collection)

    def upsert_documents(self, records: list[VectorRecord]) -> None:  # pragma: no cover
        if not records:
            return
        self._collection.upsert(
            ids=[record.source_id for record in records],
            documents=[record.content for record in records],
            metadatas=[
                {
                    **record.metadata,
                    "title": record.title,
                }
                for record in records
            ],
            embeddings=[record.embedding for record in records],
        )

    def similarity_search(
        self,
        query: str,
        embedding: list[float],
        limit: int = 5,
        metadata_filter: dict[str, Any] | None = None,
    ) -> list[SearchResult]:  # pragma: no cover
        response = self._collection.query(
            query_texts=[query],
            query_embeddings=[embedding],
            n_results=limit,
            where=metadata_filter,
        )
        ids = response.get("ids", [[]])[0]
        documents = response.get("documents", [[]])[0]
        metadatas = response.get("metadatas", [[]])[0]
        distances = response.get("distances", [[]])[0]
        results: list[SearchResult] = []
        for source_id, document, metadata, distance in zip(ids, documents, metadatas, distances, strict=False):
            results.append(
                SearchResult(
                    source_id=source_id,
                    title=metadata.get("title", source_id),
                    content=document,
                    score=1.0 - float(distance),
                    metadata=metadata,
                )
            )
        return results

    def document_count(self) -> int:  # pragma: no cover
        return self._collection.count()


def build_vector_store(settings: Settings | None = None) -> VectorStore:
    active_settings = settings or get_settings()
    if active_settings.vector_store_provider == "in_memory":
        return InMemoryVectorStore()
    if active_settings.vector_store_provider == "chroma":
        try:
            return ChromaVectorStore(active_settings)
        except Exception:
            return InMemoryVectorStore()
    return InMemoryVectorStore()
