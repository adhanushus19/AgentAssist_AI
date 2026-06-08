from __future__ import annotations

from support_copilot.core.config import Settings, get_settings
from support_copilot.providers.base import LLMProvider


class MockLLMProvider(LLMProvider):
    async def generate_completion(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.0,
    ) -> str:
        del system_prompt, temperature
        normalized = " ".join(prompt.split())
        if normalized.lower().startswith("summarize ticket:"):
            payload = normalized.split(":", 1)[1].strip()
            return f"Customer reports: {payload[:180]}"
        if normalized.lower().startswith("draft response:"):
            payload = normalized.split(":", 1)[1].strip()
            return (
                "Thanks for contacting support. "
                f"Based on the available context, {payload[:220]}. "
                "I have included the most relevant policy and resolution guidance below."
            )
        return f"AI Copilot draft: {normalized[:250]}"


def build_llm_provider(settings: Settings | None = None) -> LLMProvider:
    active_settings = settings or get_settings()
    if active_settings.llm_provider in {"openai", "azure_openai", "mock"}:
        return MockLLMProvider()
    return MockLLMProvider()
