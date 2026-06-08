from support_copilot.models.schemas import EscalationTarget, PriorityLabel, SentimentLabel, TicketIntent
from support_copilot.services.analysis import (
    classify_intent,
    detect_sentiment,
    predict_priority,
    recommend_escalation_target,
    summarize_ticket,
)


def test_analysis_pipeline_for_billing_issue():
    text = "I am frustrated because the invoice charge is wrong and I need a refund urgently."
    intent = classify_intent(text)
    sentiment, rationale = detect_sentiment(text)
    priority = predict_priority(text, sentiment)
    escalation = recommend_escalation_target(intent, priority)
    summary = summarize_ticket(text)

    assert intent == TicketIntent.billing
    assert sentiment == SentimentLabel.negative
    assert "urgency" in rationale.lower()
    assert priority == PriorityLabel.high
    assert escalation == EscalationTarget.billing_team
    assert summary.intent == TicketIntent.billing
    assert summary.priority == PriorityLabel.high
    assert summary.recommended_next_steps


def test_analysis_pipeline_for_order_status_issue():
    text = "Can you confirm whether my order shipment was delayed?"
    summary = summarize_ticket(text)

    assert summary.intent == TicketIntent.order_status
    assert summary.priority == PriorityLabel.medium
