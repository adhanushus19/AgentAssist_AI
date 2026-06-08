from __future__ import annotations

from collections import Counter

from support_copilot.models.schemas import Citation, RetrievedPassage
from support_copilot.providers.base import SearchResult
from support_copilot.providers.embeddings import HashEmbeddingProvider
from support_copilot.providers.vector_store import InMemoryVectorStore


class HybridRetriever:
    def __init__(
        self,
        embedding_provider: HashEmbeddingProvider | None = None,
        vector_store: InMemoryVectorStore | None = None,
    ) -> None:
        self.embedding_provider = embedding_provider or HashEmbeddingProvider()
        self.vector_store = vector_store or InMemoryVectorStore()

    def retrieve(
        self,
        query: str,
        limit: int = 4,
        metadata_filter: dict[str, str] | None = None,
    ) -> list[RetrievedPassage]:
        embedding = self.embedding_provider.embed_text(query)
        semantic_results = self.vector_store.similarity_search(
            query=query,
            embedding=embedding,
            limit=limit * 2,
            metadata_filter=metadata_filter,
        )
        ranked = self._rerank_with_keywords(query, semantic_results)
        return [
            RetrievedPassage(
                source_id=result.source_id,
                title=result.title,
                content=result.content,
                score=result.score,
                metadata=result.metadata,
            )
            for result in ranked[:limit]
        ]

    def to_citations(self, passages: list[RetrievedPassage]) -> list[Citation]:
        return [
            Citation(
                source_id=passage.source_id,
                title=passage.title,
                excerpt=passage.content[:180],
                score=round(passage.score, 4),
                metadata=passage.metadata,
            )
            for passage in passages
        ]

    def _rerank_with_keywords(self, query: str, results: list[SearchResult]) -> list[SearchResult]:
        query_terms = Counter(query.lower().split())
        reranked: list[SearchResult] = []
        for result in results:
            keyword_hits = sum(query_terms[token] for token in result.content.lower().split() if token in query_terms)
            adjusted_score = result.score + (0.05 * keyword_hits)
            reranked.append(
                SearchResult(
                    source_id=result.source_id,
                    title=result.title,
                    content=result.content,
                    score=adjusted_score,
                    metadata=result.metadata,
                )
            )
        return sorted(reranked, key=lambda item: item.score, reverse=True)
