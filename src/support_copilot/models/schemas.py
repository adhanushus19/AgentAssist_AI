from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class SentimentLabel(str, Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class PriorityLabel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class TicketIntent(str, Enum):
    billing = "billing"
    technical_issue = "technical_issue"
    order_status = "order_status"
    account_access = "account_access"
    general_inquiry = "general_inquiry"


class EscalationTarget(str, Enum):
    none = "none"
    billing_team = "billing_team"
    technical_support = "technical_support"
    customer_success = "customer_success"
    incident_management = "incident_management"


class ApprovalStatus(str, Enum):
    auto_approved = "auto_approved"
    requires_human_review = "requires_human_review"


class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Citation(BaseModel):
    source_id: str
    title: str
    excerpt: str
    score: float
    metadata: dict[str, Any] = Field(default_factory=dict)


class CustomerProfile(BaseModel):
    customer_id: str
    name: str
    segment: str
    tier: str
    preferred_language: str = "en"
    lifetime_value: float
    open_tickets: int
    recent_orders: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class TicketSummary(BaseModel):
    summary: str
    intent: TicketIntent
    sentiment: SentimentLabel
    priority: PriorityLabel
    recommended_next_steps: list[str] = Field(default_factory=list)


class RetrievedPassage(BaseModel):
    source_id: str
    title: str
    content: str
    score: float
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvaluationReport(BaseModel):
    faithfulness_score: float
    context_precision_score: float
    hallucination_risk: float
    overall_score: float
    rationale: str


class SupportCopilotState(BaseModel):
    ticket_id: str | None = None
    customer_id: str
    conversation_id: str = "default"
    user_message: str
    messages: list[ChatMessage] = Field(default_factory=list)
    customer_profile: CustomerProfile | None = None
    ticket_summary: TicketSummary | None = None
    retrieved_passages: list[RetrievedPassage] = Field(default_factory=list)
    draft_response: str = ""
    citations: list[Citation] = Field(default_factory=list)
    escalation_target: EscalationTarget = EscalationTarget.none
    approval_status: ApprovalStatus = ApprovalStatus.auto_approved
    qa_score: float = 0.0


class ChatRequest(BaseModel):
    customer_id: str
    message: str
    conversation_id: str = "default"
    ticket_id: str | None = None
    include_customer_context: bool = True

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Message must not be blank.")
        return stripped


class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    summary: TicketSummary
    citations: list[Citation]
    escalation_target: EscalationTarget
    approval_status: ApprovalStatus
    qa_score: float


class SummarizeTicketRequest(BaseModel):
    ticket_text: str


class SummarizeTicketResponse(BaseModel):
    summary: TicketSummary


class SuggestResponseRequest(BaseModel):
    customer_id: str
    issue: str
    conversation_id: str = "default"


class SuggestResponseResponse(BaseModel):
    response: str
    citations: list[Citation]
    approval_status: ApprovalStatus


class SentimentRequest(BaseModel):
    text: str


class SentimentResponse(BaseModel):
    sentiment: SentimentLabel
    rationale: str


class EscalationRequest(BaseModel):
    customer_id: str
    issue: str


class EscalationResponse(BaseModel):
    escalation_target: EscalationTarget
    priority: PriorityLabel
    reasoning: str


class CustomerContextRequest(BaseModel):
    customer_id: str


class CustomerContextResponse(BaseModel):
    profile: CustomerProfile
    open_ticket_ids: list[str]
    recent_order_statuses: dict[str, str]


class EvaluateResponseRequest(BaseModel):
    customer_id: str
    issue: str
    generated_response: str
    citations: list[Citation] = Field(default_factory=list)


class EvaluateResponseResponse(BaseModel):
    report: EvaluationReport


class HealthResponse(BaseModel):
    status: str
    version: str
    dependencies: dict[str, str]
