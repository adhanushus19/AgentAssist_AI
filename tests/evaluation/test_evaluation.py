from support_copilot.models.schemas import Citation
from support_copilot.services.evaluation import ResponseEvaluationService


def test_evaluation_scores_grounded_response():
    service = ResponseEvaluationService()
    report = service.evaluate(
        issue="Need help resolving an invoice discrepancy.",
        generated_response="We will validate the impacted invoice numbers and send a finance update today.",
        citations=[
            Citation(
                source_id="kb-billing-001",
                title="Billing Dispute Resolution Policy",
                excerpt="validate impacted invoice numbers and promise a finance review within one business day",
                score=0.98,
            )
        ],
    )

    assert report.faithfulness_score > 0.3
    assert report.overall_score > 0.3
