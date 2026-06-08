# Customer Support AI Copilot

Enterprise-grade, API-first support-agent copilot built with FastAPI, LangGraph-style orchestration, RAG, observability hooks, and realistic mock enterprise integrations.

## Why This Exists
- Reduce average handle time by grounding agents in knowledge, customer context, and ticket history.
- Improve response consistency with citations, QA scoring, and explicit escalation recommendations.
- Provide a production-ready backend foundation that can later swap mock adapters for real enterprise systems.

## Core Capabilities
- Knowledge-based chat with citations
- Ticket summarization
- Suggested response generation
- Sentiment analysis
- Escalation recommendation
- Customer context retrieval
- Response evaluation with grounding heuristics
- JWT auth, RBAC, rate limiting, metrics, and tracing hooks

## Architecture Snapshot
```mermaid
flowchart LR
    Agent["Support Agent / API Client"] --> API["FastAPI Service"]
    API --> Auth["JWT + RBAC + Rate Limit"]
    API --> Workflow["LangGraph Workflow"]
    Workflow --> Analysis["Ticket Analysis Agent"]
    Workflow --> Retrieval["Knowledge Retrieval Agent"]
    Workflow --> Resolution["Resolution Agent"]
    Workflow --> Escalation["Escalation Agent"]
    Workflow --> QA["QA Agent"]
    Retrieval --> Vector["Chroma / In-Memory Vector Store"]
    Workflow --> Memory["Session + Conversation + Customer Memory"]
    Workflow --> Tools["Mock CRM / Ticketing / KB / Order Tools"]
    API --> Metrics["Prometheus Metrics"]
```

## Quick Start
```powershell
python -m pip install -e .[dev]
python -m pytest
python scripts/generate_test_token.py
python -m uvicorn support_copilot.main:app --app-dir src --reload
```

## API Surface
- `POST /chat`
- `POST /summarize-ticket`
- `POST /suggest-response`
- `POST /analyze-sentiment`
- `POST /recommend-escalation`
- `POST /customer-context`
- `POST /evaluate-response`
- `GET /health`
- `GET /metrics`

## Repository Guide
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md)
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- [RAG_ARCHITECTURE.md](RAG_ARCHITECTURE.md)
- [AGENT_ARCHITECTURE.md](AGENT_ARCHITECTURE.md)
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- [TESTING_GUIDE.md](TESTING_GUIDE.md)
- [SECURITY_GUIDE.md](SECURITY_GUIDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/IMPLEMENTATION_PHASES.md](docs/IMPLEMENTATION_PHASES.md)
- [FINAL_AUDIT_REPORT.md](FINAL_AUDIT_REPORT.md)

## Current Delivery Notes
- The repository ships with mock enterprise adapters and a deterministic provider path for local verification.
- The default code path is configuration-ready for OpenAI, Azure OpenAI, and Pinecone abstractions, but local execution uses `mock` and `hash` providers unless configured otherwise.
- GitHub push is not automated from this machine because `git` is not installed on `PATH` and no remote repository has been wired yet.
