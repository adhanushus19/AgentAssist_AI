from __future__ import annotations

from support_copilot.models.schemas import (
    EscalationTarget,
    PriorityLabel,
    SentimentLabel,
    TicketIntent,
    TicketSummary,
)


def classify_intent(text: str) -> TicketIntent:
    lowered = text.lower()
    if any(term in lowered for term in ["invoice", "refund", "billing", "charge"]):
        return TicketIntent.billing
    if any(term in lowered for term in ["login", "sso", "error", "latency", "bug", "access"]):
        return TicketIntent.technical_issue
    if any(term in lowered for term in ["shipment", "shipping", "delivery", "order"]):
        return TicketIntent.order_status
    if any(term in lowered for term in ["password", "account", "locked"]):
        return TicketIntent.account_access
    return TicketIntent.general_inquiry


def detect_sentiment(text: str) -> tuple[SentimentLabel, str]:
    lowered = text.lower()
    negative_markers = ["angry", "frustrated", "urgent", "disappointed", "broken", "issue", "error"]
    positive_markers = ["thanks", "appreciate", "great", "resolved"]
    negative_score = sum(marker in lowered for marker in negative_markers)
    positive_score = sum(marker in lowered for marker in positive_markers)
    if negative_score > positive_score:
        return SentimentLabel.negative, "Language indicates friction, urgency, or dissatisfaction."
    if positive_score > negative_score:
        return SentimentLabel.positive, "Customer wording indicates a cooperative or satisfied tone."
    return SentimentLabel.neutral, "No strong positive or negative markers were detected."


def predict_priority(text: str, sentiment: SentimentLabel) -> PriorityLabel:
    lowered = text.lower()
    if "production" in lowered or "outage" in lowered:
        return PriorityLabel.critical
    if sentiment == SentimentLabel.negative and any(term in lowered for term in ["cannot", "unable", "blocked", "urgent"]):
        return PriorityLabel.high
    if "delay" in lowered or "invoice" in lowered or "refund" in lowered:
        return PriorityLabel.medium
    return PriorityLabel.low


def recommend_escalation_target(intent: TicketIntent, priority: PriorityLabel) -> EscalationTarget:
    if priority == PriorityLabel.critical:
        return EscalationTarget.incident_management
    if intent == TicketIntent.billing:
        return EscalationTarget.billing_team
    if intent in {TicketIntent.technical_issue, TicketIntent.account_access}:
        return EscalationTarget.technical_support
    if intent == TicketIntent.order_status:
        return EscalationTarget.customer_success
    return EscalationTarget.none


def summarize_ticket(text: str) -> TicketSummary:
    sentiment, _ = detect_sentiment(text)
    intent = classify_intent(text)
    priority = predict_priority(text, sentiment)
    summary = " ".join(text.split())[:220]
    next_steps = [
        "Confirm the customer identity and impacted workflow.",
        "Share the next status checkpoint and expected owner.",
    ]
    if priority in {PriorityLabel.high, PriorityLabel.critical}:
        next_steps.append("Open an escalation path and document the SLA expectation.")
    return TicketSummary(
        summary=summary,
        intent=intent,
        sentiment=sentiment,
        priority=priority,
        recommended_next_steps=next_steps,
    )
