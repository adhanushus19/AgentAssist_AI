def test_health_endpoint_is_public(client):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "vector_store" in body["dependencies"]


def test_chat_requires_authentication(client):
    response = client.post("/chat", json={"customer_id": "cust-001", "message": "Hello"})

    assert response.status_code == 401


def test_chat_enforces_roles(client, viewer_headers):
    response = client.post(
        "/chat",
        json={"customer_id": "cust-001", "message": "Please help with my billing issue."},
        headers=viewer_headers,
    )

    assert response.status_code == 403


def test_chat_returns_enterprise_response(client, auth_headers):
    response = client.post(
        "/chat",
        json={
            "customer_id": "cust-001",
            "message": "I am frustrated because the invoice charge looks wrong and I need help.",
            "conversation_id": "conv-001",
        },
        headers=auth_headers,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"]["intent"] == "billing"
    assert payload["citations"]
    assert payload["approval_status"] in {"auto_approved", "requires_human_review"}


def test_customer_context_endpoint(client, auth_headers):
    response = client.post("/customer-context", json={"customer_id": "cust-001"}, headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()
    assert payload["profile"]["tier"] == "gold"
    assert "ord-1001" in payload["recent_order_statuses"]


def test_metrics_endpoint(client):
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "support_copilot_requests_total" in response.text
