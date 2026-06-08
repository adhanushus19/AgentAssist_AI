# Deployment Guide

## Local Run
```powershell
python -m pip install -e .[dev]
python -m pytest
python -m uvicorn support_copilot.main:app --app-dir src --host 0.0.0.0 --port 8000
```

## Docker
```powershell
docker compose up --build
```

## Kubernetes Readiness
The repo includes baseline manifests under `deployment/kubernetes/`:
- Namespace
- ConfigMap
- Deployment
- Service

Recommended enterprise additions for a production rollout:
- External secret manager integration
- HorizontalPodAutoscaler
- NetworkPolicy
- PodDisruptionBudget
- OTEL collector sidecar or daemonset

## Environment Variables
Start from `.env.example` and override:
- JWT secret
- database and Redis URLs
- LLM provider credentials
- tracing and LangSmith flags

## Rollout Validation
- `GET /health` returns `ok`
- `GET /metrics` exposes counters and latency histogram
- authenticated `POST /chat` returns citations and approval metadata
- logs appear in structured JSON format
