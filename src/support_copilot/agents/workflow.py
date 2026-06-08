from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from support_copilot.models.schemas import ApprovalStatus, SupportCopilotState


class SupportCopilotWorkflow:
    def __init__(self, handlers: dict[str, Any]) -> None:
        self.handlers = handlers
        graph = StateGraph(dict)
        graph.add_node("ticket_analysis", self._ticket_analysis)
        graph.add_node("knowledge_retrieval", self._knowledge_retrieval)
        graph.add_node("resolution", self._resolution)
        graph.add_node("escalation", self._escalation)
        graph.add_node("quality_assurance", self._quality_assurance)
        graph.add_edge(START, "ticket_analysis")
        graph.add_edge("ticket_analysis", "knowledge_retrieval")
        graph.add_edge("knowledge_retrieval", "resolution")
        graph.add_edge("resolution", "escalation")
        graph.add_edge("escalation", "quality_assurance")
        graph.add_edge("quality_assurance", END)
        self.graph = graph.compile()

    async def run(self, state: SupportCopilotState) -> SupportCopilotState:
        result = await self.graph.ainvoke(state.model_dump(mode="python"))
        return SupportCopilotState.model_validate(result)

    async def _ticket_analysis(self, state: dict[str, Any]) -> dict[str, Any]:
        return {**state, **(await self.handlers["ticket_analysis"](state))}

    async def _knowledge_retrieval(self, state: dict[str, Any]) -> dict[str, Any]:
        return {**state, **(await self.handlers["knowledge_retrieval"](state))}

    async def _resolution(self, state: dict[str, Any]) -> dict[str, Any]:
        return {**state, **(await self.handlers["resolution"](state))}

    async def _escalation(self, state: dict[str, Any]) -> dict[str, Any]:
        return {**state, **(await self.handlers["escalation"](state))}

    async def _quality_assurance(self, state: dict[str, Any]) -> dict[str, Any]:
        updates = await self.handlers["quality_assurance"](state)
        qa_score = float(updates.get("qa_score", 0.0))
        updates["approval_status"] = (
            ApprovalStatus.requires_human_review if qa_score < 0.75 else ApprovalStatus.auto_approved
        )
        return {**state, **updates}
