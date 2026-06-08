import pytest

from support_copilot.models.schemas import Citation, EscalationRequest, EvaluateResponseRequest, SentimentRequest, SuggestResponseRequest
from support_copilot.services.copilot import SupportCopilotService


@pytest.mark.asyncio
async def test_service_methods_cover_core_flows(service: SupportCopilotService):
    sentiment = await service.analyze_sentiment(SentimentRequest(text="We are frustrated because login is failing."))
    escalation = await service.recommend_escalation(
        EscalationRequest(customer_id="cust-001", issue="Our SSO login is failing in production.")
    )
    suggestion = await service.suggest_response(
        SuggestResponseRequest(customer_id="cust-001", issue="The invoice amount looks incorrect.")
    )
    context = await service.customer_context("cust-001")
    evaluation = await service.evaluate_response(
        EvaluateResponseRequest(
            customer_id="cust-001",
            issue="Invoice appears incorrect.",
            generated_response="We are reviewing the invoice and will send an update today.",
            citations=[Citation(source_id="kb-billing-001", title="Billing Policy", excerpt="validate impacted invoice numbers", score=0.9)],
        )
    )

    assert sentiment.sentiment.value == "negative"
    assert escalation.escalation_target.value in {"technical_support", "incident_management"}
    assert suggestion.citations
    assert context.profile.customer_id == "cust-001"
    assert evaluation.report.overall_score > 0
