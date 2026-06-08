# System Design

## Design Goals
- Support enterprise support teams, not consumer chat use cases
- Keep the service modular enough to swap infrastructure providers later
- Make observability and governance part of the default flow
- Prefer deterministic local behavior for reliable tests and portfolio review

## Major Design Decisions
- FastAPI + Pydantic for strongly typed async APIs
- LangGraph workflow to express multi-agent sequencing
- Hash embeddings and mock LLM locally, with provider abstraction for future OpenAI or Azure OpenAI integration
- Hybrid retrieval via vector similarity plus keyword reranking
- In-memory memory stores for local development, interface-ready for Redis-backed replacements

## Public Interfaces
- Request/response contracts in `src/support_copilot/models/schemas.py`
- Security contracts in `src/support_copilot/core/security.py`
- Provider contracts in `src/support_copilot/providers/base.py`
- Workflow contract in `src/support_copilot/agents/workflow.py`

## Operational Boundaries
- Business logic lives in `services/`
- Adapters live in `integrations/` and `providers/`
- Ingestion and retrieval live in `rag/`
- API-only concerns live in `api/`
- Metrics and tracing hooks live in `observability/` and `core/`
