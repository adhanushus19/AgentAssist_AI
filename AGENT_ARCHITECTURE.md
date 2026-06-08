# Agent Architecture

## Agents
1. Ticket Analysis Agent
2. Knowledge Retrieval Agent
3. Resolution Agent
4. Escalation Agent
5. Quality Assurance Agent

## Workflow State
The shared `SupportCopilotState` carries:
- customer and ticket identifiers
- current user message
- message history
- customer profile
- ticket summary
- retrieved passages
- citations
- draft response
- escalation target
- approval status
- QA score

## Execution Graph
```mermaid
flowchart LR
    A["Ticket Analysis"] --> B["Knowledge Retrieval"]
    B --> C["Resolution"]
    C --> D["Escalation"]
    D --> E["Quality Assurance"]
```

## Governance
- The QA step sets the final approval status
- The response model surfaces governance state to the caller
- Escalation is explicit rather than hidden inside free-form text
