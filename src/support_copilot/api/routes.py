from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from support_copilot.api.deps import enforce_rate_limit, get_service
from support_copilot.core.security import Principal, require_roles
from support_copilot.models.schemas import (
    ChatRequest,
    ChatResponse,
    CustomerContextRequest,
    CustomerContextResponse,
    EscalationRequest,
    EscalationResponse,
    EvaluateResponseRequest,
    EvaluateResponseResponse,
    HealthResponse,
    SentimentRequest,
    SentimentResponse,
    SuggestResponseRequest,
    SuggestResponseResponse,
    SummarizeTicketRequest,
    SummarizeTicketResponse,
)
from support_copilot.observability.metrics import metrics_response
from support_copilot.services.copilot import SupportCopilotService

router = APIRouter()
agent_dependency = Depends(require_roles("support_agent", "support_lead", "admin"))


@router.post("/chat", response_model=ChatResponse, dependencies=[agent_dependency])
async def chat(
    request: ChatRequest,
    service: Annotated[SupportCopilotService, Depends(get_service)],
    principal: Annotated[Principal, Depends(enforce_rate_limit)],
) -> ChatResponse:
    del principal
    return await service.chat(request)


@router.post("/summarize-ticket", response_model=SummarizeTicketResponse, dependencies=[agent_dependency])
async def summarize_ticket(
    request: SummarizeTicketRequest,
    service: Annotated[SupportCopilotService, Depends(get_service)],
    principal: Annotated[Principal, Depends(enforce_rate_limit)],
) -> SummarizeTicketResponse:
    del principal
    return await service.summarize_ticket(request)


@router.post("/suggest-response", response_model=SuggestResponseResponse, dependencies=[agent_dependency])
async def suggest_response(
    request: SuggestResponseRequest,
    service: Annotated[SupportCopilotService, Depends(get_service)],
    principal: Annotated[Principal, Depends(enforce_rate_limit)],
) -> SuggestResponseResponse:
    del principal
    return await service.suggest_response(request)


@router.post("/analyze-sentiment", response_model=SentimentResponse, dependencies=[agent_dependency])
async def analyze_sentiment(
    request: SentimentRequest,
    service: Annotated[SupportCopilotService, Depends(get_service)],
    principal: Annotated[Principal, Depends(enforce_rate_limit)],
) -> SentimentResponse:
    del principal
    return await service.analyze_sentiment(request)


@router.post("/recommend-escalation", response_model=EscalationResponse, dependencies=[agent_dependency])
async def recommend_escalation(
    request: EscalationRequest,
    service: Annotated[SupportCopilotService, Depends(get_service)],
    principal: Annotated[Principal, Depends(enforce_rate_limit)],
) -> EscalationResponse:
    del principal
    return await service.recommend_escalation(request)


@router.post("/customer-context", response_model=CustomerContextResponse, dependencies=[agent_dependency])
async def customer_context(
    request: CustomerContextRequest,
    service: Annotated[SupportCopilotService, Depends(get_service)],
    principal: Annotated[Principal, Depends(enforce_rate_limit)],
) -> CustomerContextResponse:
    del principal
    return await service.customer_context(request.customer_id)


@router.post("/evaluate-response", response_model=EvaluateResponseResponse, dependencies=[agent_dependency])
async def evaluate_response(
    request: EvaluateResponseRequest,
    service: Annotated[SupportCopilotService, Depends(get_service)],
    principal: Annotated[Principal, Depends(enforce_rate_limit)],
) -> EvaluateResponseResponse:
    del principal
    return await service.evaluate_response(request)


@router.get("/health", response_model=HealthResponse)
async def health(
    service: Annotated[SupportCopilotService, Depends(get_service)],
) -> HealthResponse:
    return await service.health()


@router.get("/metrics")
async def metrics():
    return metrics_response()
