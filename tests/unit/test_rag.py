from pathlib import Path

from support_copilot.providers.base import KnowledgeDocument
from support_copilot.providers.embeddings import HashEmbeddingProvider
from support_copilot.providers.vector_store import InMemoryVectorStore
from support_copilot.rag.ingestion import DocumentIngestionService
from support_copilot.rag.retriever import HybridRetriever


def test_chunking_and_retrieval_flow():
    vector_store = InMemoryVectorStore()
    ingestion = DocumentIngestionService(HashEmbeddingProvider(), vector_store, chunk_size=80, chunk_overlap=10)
    retriever = HybridRetriever(HashEmbeddingProvider(), vector_store)

    count = ingestion.ingest_documents(
        [
            KnowledgeDocument(
                source_id="faq-1",
                title="Refund FAQ",
                content=(
                    "Refund requests must reference the invoice number and the impacted billing period. "
                    "Finance responds within one business day."
                ),
                metadata={"category": "billing"},
            )
        ]
    )
    results = retriever.retrieve("Need help with invoice refund", metadata_filter={"category": "billing"})

    assert count >= 1
    assert results
    assert any("invoice" in result.content.lower() for result in results)


def test_html_file_ingestion():
    temp_path = Path("tests/.tmp_support_article.html")
    temp_path.write_text("<html><body><p>SSO latency troubleshooting guide</p></body></html>", encoding="utf-8")
    try:
        document = DocumentIngestionService().ingest_file(temp_path, metadata={"category": "technical_issue"})
        assert document.content_type == "text/html"
        assert "SSO latency" in document.content
    finally:
        temp_path.unlink(missing_ok=True)
