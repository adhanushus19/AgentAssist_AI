# RAG Architecture

## Scope
The retrieval layer supports ingestion, chunking, embeddings, vector search, keyword reranking, metadata filtering, and citation generation.

## Pipeline
```mermaid
flowchart LR
    Source["PDF / DOCX / HTML / FAQ / TXT"] --> Extract["Text Extraction"]
    Extract --> Chunk["Chunking"]
    Chunk --> Embed["Embedding Provider"]
    Embed --> Store["Vector Store"]
    Query["Agent Query"] --> Search["Semantic Search"]
    Search --> Rerank["Keyword Rerank"]
    Rerank --> Cite["Citation Assembly"]
```

## Current Implementation
- `DocumentIngestionService` handles ingestion and chunking
- `HashEmbeddingProvider` provides deterministic local embeddings
- `HybridRetriever` adds keyword-aware reranking
- `Citation` objects preserve source identity and metadata for grounded responses

## Enterprise Extension Path
- Replace hash embeddings with OpenAI or Azure OpenAI embeddings
- Keep Pinecone and Chroma behind the same vector store contract
- Add source freshness, tenant filtering, and document access policies
