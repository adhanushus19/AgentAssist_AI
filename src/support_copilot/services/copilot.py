from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from support_copilot.agents.workflow import SupportCopilotWorkflow
from support_copilot.core.config import Settings, get_settings
from support_copilot.integrations.mock_clients import (
    MockCRMClient,
    MockKnowledgeBaseClient,
    MockOrderManagementClient,
    MockTicketingClient,
)
from support_copilot.memory.store import (
    InMemoryConversationStore,
    InMemoryCustomerHistoryStore,
    InMemorySessionStore,
)
from support_copilot.models.schemas import (
    ApprovalStatus,
    ChatMessage,
    ChatRequest,
    ChatResponse,
    Citation,
    CustomerProfile,
    CustomerContextResponse,
    EscalationRequest,
    EscalationResponse,
    EvaluateResponseRequest,
    EvaluateResponseResponse,
    EscalationTarget,
    HealthResponse,
    PriorityLabel,
    RetrievedPassage,
    SentimentLabel,
    SentimentRequest,
    SentimentResponse,
    SuggestResponseRequest,
    SuggestResponseResponse,
    SummarizeTicketRequest,
    SummarizeTicketResponse,
    SupportCopilotState,
    TicketSummary,
)
from support_copilot.providers.base import KnowledgeDocument
from support_copilot.providers.embeddings import HashEmbeddingProvider
from support_copilot.providers.llm import build_llm_provider
from support_copilot.providers.vector_store import build_vector_store
from support_copilot.rag.ingestion import DocumentIngestionService
from support_copilot.rag.retriever import HybridRetriever
from support_copilot.services.analysis import (
    classify_intent,
    detect_sentiment,
    predict_priority,
    recommend_escalation_target,
    summarize_ticket,
)
from support_copilot.services.evaluation import ResponseEvaluationService


class SupportCopilotService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.crm_client = MockCRMClient()
        self.ticketing_client = MockTicketingClient()
        self.knowledge_client = MockKnowledgeBaseClient()
        self.order_client = MockOrderManagementClient()

        self.embedding_provider = HashEmbeddingProvider()
        self.vector_store = build_vector_store(self.settings)
        self.ingestion_service = DocumentIngestionService(self.embedding_provider, self.vector_store)
        self.retriever = HybridRetriever(self.embedding_provider, self.vector_store)
        self.llm_provider = build_llm_provider(self.settings)
        self.evaluation_service = ResponseEvaluationService()

        self.session_store = InMemorySessionStore()
        self.conversation_store = InMemoryConversationStore()
        self.customer_history_store = InMemoryCustomerHistoryStore()
        self._seeded = False

        self.workflow = SupportCopilotWorkflow(
            {
                "ticket_analysis": self._ticket_analysis_handler,
                "knowledge_retrieval": self._knowledge_retrieval_handler,
                "resolution": self._resolution_handler,
                "escalation": self._escalation_handler,
                "quality_assurance": self._quality_assurance_handler,
            }
        )

    async def initialize(self) -> None:
        if self._seeded or not self.settings.seed_demo_knowledge:
            return
        if self.vector_store.document_count() == 0:
            self.ingestion_service.ingest_documents(self.knowledge_client.list_documents())
        self._seeded = True

    async def chat(self, request: ChatRequest) -> ChatResponse:
        await self.initialize()
        history = await self.conversation_store.get_messages(request.conversation_id)
        state = SupportCopilotState(
            ticket_id=request.ticket_id,
            customer_id=request.customer_id,
            conversation_id=request.conversation_id,
            user_message=request.message,
            messages=history,
            customer_profile=self.crm_client.get_customer(request.customer_id) if request.include_customer_context else None,
        )
        final_state = await self.workflow.run(state)
        await self.conversation_store.append(
            request.conversation_id,
            ChatMessage(role="user", content=request.message),
        )
        await self.conversation_store.append(
            request.conversation_id,
            ChatMessage(role="assistant", content=final_state.draft_response),
        )
        await self.customer_history_store.record_event(
            request.customer_id,
            f"{datetime.now(UTC).isoformat()}: responded to {request.message[:80]}",
        )
        return ChatResponse(
            conversation_id=request.conversation_id,
            response=final_state.draft_response,
            summary=final_state.ticket_summary or summarize_ticket(request.message),
            citations=final_state.citations,
            escalation_target=final_state.escalation_target,
            approval_status=final_state.approval_status,
            qa_score=final_state.qa_score,
        )

    async def summarize_ticket(self, request: SummarizeTicketRequest) -> SummarizeTicketResponse:
        await self.initialize()
        return SummarizeTicketResponse(summary=summarize_ticket(request.ticket_text))

    async def suggest_response(self, request: SuggestResponseRequest) -> SuggestResponseResponse:
        await self.initialize()
        passages = self.retriever.retrieve(request.issue)
        citations = self.retriever.to_citations(passages)
        draft = await self.llm_provider.generate_completion(
            f"Draft response: {request.issue} Sources: {' | '.join(passage.content for passage in passages)}"
        )
        report = self.evaluation_service.evaluate(request.issue, draft, citations)
        return SuggestResponseResponse(
            response=draft,
            citations=citations,
            approval_status=ApprovalStatus.auto_approved if report.overall_score >= 0.75 else ApprovalStatus.requires_human_review,
        )

    async def analyze_sentiment(self, request: SentimentRequest) -> SentimentResponse:
        await self.initialize()
        sentiment, rationale = detect_sentiment(request.text)
        return SentimentResponse(sentiment=sentiment, rationale=rationale)

    async def recommend_escalation(self, request: EscalationRequest) -> EscalationResponse:
        await self.initialize()
        sentiment, _ = detect_sentiment(request.issue)
        intent = classify_intent(request.issue)
        priority = predict_priority(request.issue, sentiment)
        target = recommend_escalation_target(intent, priority)
        return EscalationResponse(
            escalation_target=target,
            priority=priority,
            reasoning=(
                f"Intent={intent.value}, sentiment={sentiment.value}, priority={priority.value}. "
                "Recommendation routes to the owning enterprise support function."
            ),
        )

    async def customer_context(self, customer_id: str) -> CustomerContextResponse:
        await self.initialize()
        profile = self.crm_client.get_customer(customer_id)
        tickets = self.ticketing_client.get_ticket_history(customer_id)
        order_statuses = {order_id: self.order_client.get_order_status(order_id) for order_id in profile.recent_orders}
        return CustomerContextResponse(
            profile=profile,
            open_ticket_ids=[ticket["ticket_id"] for ticket in tickets if ticket["status"] != "resolved"],
            recent_order_statuses=order_statuses,
        )

    async def evaluate_response(self, request: EvaluateResponseRequest) -> EvaluateResponseResponse:
        await self.initialize()
        report = self.evaluation_service.evaluate(
            request.issue,
            request.generated_response,
            request.citations,
        )
        return EvaluateResponseResponse(report=report)

    async def health(self) -> HealthResponse:
        await self.initialize()
        return HealthResponse(
            status="ok",
            version="0.1.0",
            dependencies={
                "crm": self.crm_client.healthcheck(),
                "ticketing": self.ticketing_client.healthcheck(),
                "knowledge_base": self.knowledge_client.healthcheck(),
                "order_management": self.order_client.healthcheck(),
                "vector_store": self.vector_store.__class__.__name__,
            },
        )

    async def ingest_documents(self, documents: list[KnowledgeDocument]) -> int:
        await self.initialize()
        return self.ingestion_service.ingest_documents(documents)

    async def _ticket_analysis_handler(self, state: dict[str, Any]) -> dict[str, Any]:
        summary = summarize_ticket(state["user_message"])
        profile = state.get("customer_profile") or self.crm_client.get_customer(state["customer_id"])
        return {
            "ticket_summary": summary,
            "customer_profile": profile,
        }

    async def _knowledge_retrieval_handler(self, state: dict[str, Any]) -> dict[str, Any]:
        summary = TicketSummary.model_validate(state["ticket_summary"])
        metadata_filter = None
        if summary.intent.value in {"billing", "technical_issue", "order_status"}:
            metadata_filter = {"category": summary.intent.value}
        passages = self.retriever.retrieve(state["user_message"], metadata_filter=metadata_filter)
        citations = self.retriever.to_citations(passages)
        return {
            "retrieved_passages": passages,
            "citations": citations,
        }

    async def _resolution_handler(self, state: dict[str, Any]) -> dict[str, Any]:
        profile = CustomerProfile.model_validate(state["customer_profile"])
        passages = [RetrievedPassage.model_validate(passage) for passage in state.get("retrieved_passages", [])]
        context_fragments = [passage.content for passage in passages]
        if profile.recent_orders:
            statuses = [self.order_client.get_order_status(order_id) for order_id in profile.recent_orders]
            context_fragments.append(f"Recent order statuses: {', '.join(statuses)}")
        draft = await self.llm_provider.generate_completion(
            f"Draft response: {state['user_message']} Context: {' '.join(context_fragments)}"
        )
        return {
            "draft_response": draft,
        }

    async def _escalation_handler(self, state: dict[str, Any]) -> dict[str, Any]:
        summary = TicketSummary.model_validate(state["ticket_summary"])
        target = recommend_escalation_target(summary.intent, summary.priority)
        return {
            "escalation_target": target,
        }

    async def _quality_assurance_handler(self, state: dict[str, Any]) -> dict[str, Any]:
        citations = [Citation.model_validate(citation) for citation in state.get("citations", [])]
        report = self.evaluation_service.evaluate(
            state["user_message"],
            state.get("draft_response", ""),
            citations,
        )
        return {
            "qa_score": report.overall_score,
        }
