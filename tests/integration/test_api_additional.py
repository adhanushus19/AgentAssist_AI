def test_remaining_agent_endpoints(client, auth_headers):
    summarize = client.post(
        "/summarize-ticket",
        json={"ticket_text": "Users are blocked from logging in with SSO and are frustrated."},
        headers=auth_headers,
    )
    suggest = client.post(
        "/suggest-response",
        json={"customer_id": "cust-001", "issue": "The invoice amount looks incorrect."},
        headers=auth_headers,
    )
    sentiment = client.post(
        "/analyze-sentiment",
        json={"text": "We are frustrated that this issue is still unresolved."},
        headers=auth_headers,
    )
    escalation = client.post(
        "/recommend-escalation",
        json={"customer_id": "cust-001", "issue": "Production login is down and users are blocked."},
        headers=auth_headers,
    )
    evaluate = client.post(
        "/evaluate-response",
        json={
            "customer_id": "cust-001",
            "issue": "Invoice discrepancy",
            "generated_response": "We will validate the invoice and send a finance update within one business day.",
            "citations": [
                {
                    "source_id": "kb-billing-001",
                    "title": "Billing Dispute Resolution Policy",
                    "excerpt": "validate impacted invoice numbers and promise a finance review within one business day",
                    "score": 0.99,
                    "metadata": {},
                }
            ],
        },
        headers=auth_headers,
    )

    assert summarize.status_code == 200
    assert suggest.status_code == 200
    assert suggest.json()["citations"]
    assert sentiment.json()["sentiment"] == "negative"
    assert escalation.json()["priority"] in {"high", "critical"}
    assert evaluate.json()["report"]["overall_score"] > 0
