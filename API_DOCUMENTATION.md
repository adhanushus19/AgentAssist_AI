# API Documentation

## Authentication
All agent endpoints require a bearer token with at least one of: `support_agent`, `support_lead`, or `admin`.

Use the local helper to create a test token:
```powershell
python scripts/generate_test_token.py
```

## Endpoints
| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/chat` | Grounded support-agent response with citations and governance metadata |
| POST | `/summarize-ticket` | Ticket summary, intent, sentiment, priority, next steps |
| POST | `/suggest-response` | Draft agent response with citations |
| POST | `/analyze-sentiment` | Sentiment label and rationale |
| POST | `/recommend-escalation` | Escalation target, priority, and reasoning |
| POST | `/customer-context` | CRM profile, open tickets, recent order statuses |
| POST | `/evaluate-response` | Response quality report |
| GET | `/health` | Dependency health snapshot |
| GET | `/metrics` | Prometheus metrics |

## Example: `POST /chat`
```json
{
  "customer_id": "cust-001",
  "message": "I am frustrated because the invoice charge looks wrong and I need help.",
  "conversation_id": "conv-001"
}
```

Example response shape:
```json
{
  "conversation_id": "conv-001",
  "response": "Thanks for contacting support...",
  "summary": {
    "summary": "I am frustrated because the invoice charge looks wrong and I need help.",
    "intent": "billing",
    "sentiment": "negative",
    "priority": "high",
    "recommended_next_steps": [
      "Confirm the customer identity and impacted workflow.",
      "Share the next status checkpoint and expected owner."
    ]
  },
  "citations": [],
  "escalation_target": "billing_team",
  "approval_status": "auto_approved",
  "qa_score": 0.82
}
```

## Human-In-The-Loop
- `approval_status=auto_approved` means the response crossed the local QA threshold.
- `approval_status=requires_human_review` means the answer should be reviewed before being sent to a customer.
