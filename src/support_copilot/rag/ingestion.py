from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PyPDF2 import PdfReader
from docx import Document as WordDocument

from support_copilot.providers.base import KnowledgeDocument, VectorRecord, detect_content_type
from support_copilot.providers.embeddings import HashEmbeddingProvider
from support_copilot.providers.vector_store import InMemoryVectorStore


class DocumentIngestionService:
    def __init__(
        self,
        embedding_provider: HashEmbeddingProvider | None = None,
        vector_store: InMemoryVectorStore | None = None,
        chunk_size: int = 320,
        chunk_overlap: int = 40,
    ) -> None:
        self.embedding_provider = embedding_provider or HashEmbeddingProvider()
        self.vector_store = vector_store or InMemoryVectorStore()
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def ingest_documents(self, documents: Iterable[KnowledgeDocument]) -> int:
        records: list[VectorRecord] = []
        for document in documents:
            for index, chunk in enumerate(self.chunk_text(document.content)):
                source_id = f"{document.source_id}-chunk-{index}"
                records.append(
                    VectorRecord(
                        source_id=source_id,
                        title=document.title,
                        content=chunk,
                        embedding=self.embedding_provider.embed_text(chunk),
                        metadata={**document.metadata, "parent_source_id": document.source_id},
                    )
                )
        self.vector_store.upsert_documents(records)
        return len(records)

    def ingest_file(self, path: str | Path, metadata: dict[str, str] | None = None) -> KnowledgeDocument:
        resolved = Path(path)
        content_type = detect_content_type(resolved)
        text = self.extract_text(resolved, content_type)
        return KnowledgeDocument(
            source_id=resolved.stem,
            title=resolved.stem.replace("_", " ").title(),
            content=text,
            content_type=content_type,
            metadata=metadata or {},
        )

    def extract_text(self, path: Path, content_type: str) -> str:
        if content_type == "application/pdf":  # pragma: no cover
            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        if content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":  # pragma: no cover
            document = WordDocument(str(path))
            return "\n".join(paragraph.text for paragraph in document.paragraphs)
        if content_type == "text/html":
            raw = path.read_text(encoding="utf-8")
            return (
                raw.replace("<br>", "\n")
                .replace("<br/>", "\n")
                .replace("<p>", "")
                .replace("</p>", "\n")
                .replace("<html>", "")
                .replace("</html>", "")
                .replace("<body>", "")
                .replace("</body>", "")
            )
        return path.read_text(encoding="utf-8")

    def chunk_text(self, text: str) -> list[str]:
        normalized = " ".join(text.split())
        if len(normalized) <= self.chunk_size:
            return [normalized]
        chunks: list[str] = []
        start = 0
        while start < len(normalized):
            end = min(len(normalized), start + self.chunk_size)
            chunks.append(normalized[start:end].strip())
            if end == len(normalized):
                break
            start = max(end - self.chunk_overlap, 0)
        return chunks
