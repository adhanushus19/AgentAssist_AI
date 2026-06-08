# Testing Guide

## Test Layers
- Unit tests for analysis, security, retrieval, memory, providers, and infrastructure hooks
- Integration tests for FastAPI endpoints and auth behavior
- Workflow tests for LangGraph orchestration and state persistence
- Evaluation tests for response-quality scoring behavior

## Run Commands
```powershell
python -m pytest
```

## Current Quality Gate
- coverage threshold: `90%`
- current verified result on this machine: `20 passed`, `96.69% coverage`

## Recommended Additions
- contract tests for real provider adapters
- locust-based load scenarios against `/chat`
- regression datasets for RAG quality evaluation
