# Architecture

## System Overview
The platform is designed as an API-first support-copilot backend. The core request flow authenticates an agent, loads customer and ticket context, retrieves grounded knowledge, drafts a response, scores quality, and returns both the answer and governance metadata.

## Component Diagram
```mermaid
flowchart TB
    Client["Client / Internal Tool"] --> Gateway["FastAPI API Layer"]
    Gateway --> Security["Security Layer"]
    Gateway --> Copilot["SupportCopilotService"]
    Copilot --> Workflow["LangGraph Workflow"]
    Copilot --> Memory["Memory Stores"]
    Copilot --> Eval["Evaluation Service"]
    Copilot --> Integrations["Enterprise Tool Adapters"]
    Workflow --> Retriever["Hybrid Retriever"]
    Retriever --> VectorStore["Chroma / In-Memory Store"]
    Integrations --> CRM["CRM"]
    Integrations --> Ticketing["Ticketing"]
    Integrations --> KB["Knowledge Base"]
    Integrations --> OMS["Order Management"]
```

## Request Sequence
```mermaid
sequenceDiagram
    participant Agent
    participant API
    participant Workflow
    participant Tools
    participant Store

    Agent->>API: POST /chat
    API->>API: Validate JWT, RBAC, rate limit
    API->>Workflow: Initialize SupportCopilotState
    Workflow->>Tools: Load customer + ticket context
    Workflow->>Store: Retrieve relevant knowledge chunks
    Workflow->>Workflow: Draft response + QA score
    Workflow-->>API: Response, citations, escalation, approval
    API-->>Agent: ChatResponse
```

## Deployment View
```mermaid
flowchart LR
    App["FastAPI Container"] --> Postgres["PostgreSQL"]
    App --> Redis["Redis"]
    App --> Chroma["Chroma / In-Memory"]
    App --> OTEL["OpenTelemetry Collector"]
    Prom["Prometheus"] --> App
    Grafana["Grafana"] --> Prom
```

## Key Principles
- API-first, with no frontend coupling in the first wave
- Pluggable providers for LLMs, embeddings, and vector stores
- Human-in-the-loop is explicit in the response model
- Mock enterprise adapters keep tests deterministic while preserving realistic workflows
