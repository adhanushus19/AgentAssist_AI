from __future__ import annotations

from support_copilot.models.schemas import Citation, EvaluationReport


class ResponseEvaluationService:
    def evaluate(self, issue: str, generated_response: str, citations: list[Citation]) -> EvaluationReport:
        grounded_terms = {
            term.strip(".,").lower()
            for citation in citations
            for term in citation.excerpt.split()
        }
        response_terms = {term.strip(".,").lower() for term in generated_response.split()}
        issue_terms = {term.strip(".,").lower() for term in issue.split()}
        overlap = len((response_terms & grounded_terms) | (response_terms & issue_terms))
        denominator = max(len(response_terms), 1)
        faithfulness = min(overlap / denominator + (0.1 if citations else 0.0), 1.0)
        context_precision = min(len(citations) / 4.0, 1.0)
        hallucination_risk = round(max(0.0, 1.0 - faithfulness), 4)
        overall = round((faithfulness * 0.5) + (context_precision * 0.3) + ((1 - hallucination_risk) * 0.2), 4)
        return EvaluationReport(
            faithfulness_score=round(faithfulness, 4),
            context_precision_score=round(context_precision, 4),
            hallucination_risk=hallucination_risk,
            overall_score=overall,
            rationale=(
                "Score blends lexical grounding, citation coverage, and hallucination risk proxies. "
                "Use the report as a lightweight gate before human approval."
            ),
        )
