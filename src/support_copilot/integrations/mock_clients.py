from __future__ import annotations

from typing import Any

from support_copilot.models.schemas import CustomerProfile
from support_copilot.providers.base import EnterpriseToolClient, KnowledgeDocument


class MockCRMClient(EnterpriseToolClient):
    def __init__(self) -> None:
        self._profiles: dict[str, CustomerProfile] = {
            "cust-001": CustomerProfile(
                customer_id="cust-001",
                name="Avery Johnson",
                segment="enterprise",
                tier="gold",
                lifetime_value=245000.0,
                open_tickets=2,
                recent_orders=["ord-1001", "ord-1002"],
                notes=["Prefers concise updates.", "Has a renewal due next quarter."],
            ),
            "cust-002": CustomerProfile(
                customer_id="cust-002",
                name="Morgan Lee",
                segment="mid_market",
                tier="silver",
                lifetime_value=82000.0,
                open_tickets=1,
                recent_orders=["ord-1003"],
                notes=["Escalated onboarding issue last month."],
            ),
        }

    def get_customer(self, customer_id: str) -> CustomerProfile:
        return self._profiles.get(
            customer_id,
            CustomerProfile(
                customer_id=customer_id,
                name="Unknown Customer",
                segment="unknown",
                tier="standard",
                lifetime_value=0.0,
                open_tickets=0,
                recent_orders=[],
                notes=["No CRM profile found; verify identity before sharing account details."],
            ),
        )

    def healthcheck(self) -> str:
        return "ok"


class MockTicketingClient(EnterpriseToolClient):
    def __init__(self) -> None:
        self._ticket_history: dict[str, list[dict[str, Any]]] = {
            "cust-001": [
                {"ticket_id": "t-100", "summary": "Billing discrepancy on April invoice", "status": "open"},
                {"ticket_id": "t-101", "summary": "SSO login latency for EU users", "status": "investigating"},
            ],
            "cust-002": [
                {"ticket_id": "t-200", "summary": "Requested order shipment update", "status": "resolved"},
            ],
        }

    def get_ticket_history(self, customer_id: str) -> list[dict[str, Any]]:
        return list(self._ticket_history.get(customer_id, []))

    def healthcheck(self) -> str:
        return "ok"


class MockKnowledgeBaseClient(EnterpriseToolClient):
    def __init__(self) -> None:
        self._documents: list[KnowledgeDocument] = [
            KnowledgeDocument(
                source_id="kb-billing-001",
                title="Billing Dispute Resolution Policy",
                content=(
                    "Agents should acknowledge invoice disputes, validate impacted invoice numbers, "
                    "and promise a finance review within one business day. Enterprise gold customers "
                    "must receive proactive status updates every four hours for unresolved billing issues."
                ),
                metadata={"category": "billing", "team": "billing_team"},
            ),
            KnowledgeDocument(
                source_id="kb-tech-001",
                title="SSO Incident Triage Runbook",
                content=(
                    "When authentication latency affects multiple users, verify identity provider health, "
                    "collect timestamps, browser details, and region, then route to technical support if "
                    "the issue impacts access to production workflows."
                ),
                metadata={"category": "technical_issue", "team": "technical_support"},
            ),
            KnowledgeDocument(
                source_id="kb-order-001",
                title="Order Tracking Support Guide",
                content=(
                    "For delayed shipments, confirm the latest fulfillment milestone, share the carrier "
                    "tracking status, and escalate to customer success when delay risk exceeds forty-eight hours."
                ),
                metadata={"category": "order_status", "team": "customer_success"},
            ),
            KnowledgeDocument(
                source_id="kb-qa-001",
                title="Response Quality Checklist",
                content=(
                    "Every drafted response must cite the relevant knowledge source, avoid unsupported claims, "
                    "and clearly separate confirmed facts from next-step commitments."
                ),
                metadata={"category": "quality", "team": "qa"},
            ),
        ]

    def list_documents(self) -> list[KnowledgeDocument]:
        return list(self._documents)

    def healthcheck(self) -> str:
        return "ok"


class MockOrderManagementClient(EnterpriseToolClient):
    def __init__(self) -> None:
        self._statuses = {
            "ord-1001": "processing",
            "ord-1002": "delayed_weather_hold",
            "ord-1003": "delivered",
        }

    def get_order_status(self, order_id: str) -> str:
        return self._statuses.get(order_id, "unknown")

    def healthcheck(self) -> str:
        return "ok"
