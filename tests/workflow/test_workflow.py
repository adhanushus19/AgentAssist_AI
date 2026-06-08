import pytest

from support_copilot.models.schemas import ChatRequest
from support_copilot.services.copilot import SupportCopilotService


@pytest.mark.asyncio
async def test_workflow_preserves_citations_and_history(service: SupportCopilotService):
    response = await service.chat(
        ChatRequest(
            customer_id="cust-001",
            message="We are seeing SSO login latency and users are blocked from production access.",
            conversation_id="workflow-conv",
        )
    )
    history = await service.conversation_store.get_messages("workflow-conv")

    assert response.citations
    assert response.escalation_target.value in {"technical_support", "incident_management"}
    assert len(history) == 2
    assert history[0].role == "user"
    assert history[1].role == "assistant"
