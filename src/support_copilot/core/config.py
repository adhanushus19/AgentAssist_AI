from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Customer Support AI Copilot"
    environment: Literal["local", "test", "staging", "production"] = "local"
    debug: bool = False
    api_prefix: str = ""

    jwt_secret_key: str = "local-development-secret-key-with-32-bytes"
    jwt_algorithm: str = "HS256"
    access_token_expiry_minutes: int = 60

    postgres_dsn: str = "postgresql+psycopg://support:support@localhost:5432/support_copilot"
    redis_url: str = "redis://localhost:6379/0"
    vector_store_provider: Literal["chroma", "pinecone", "in_memory"] = "chroma"
    chroma_collection: str = "support_copilot_knowledge"
    llm_provider: Literal["openai", "azure_openai", "mock"] = "mock"
    embedding_provider: Literal["openai", "azure_openai", "hash"] = "hash"

    openai_api_key: str | None = None
    azure_openai_api_key: str | None = None
    azure_openai_endpoint: str | None = None
    pinecone_api_key: str | None = None
    pinecone_index: str | None = None

    rate_limit_requests: int = 120
    rate_limit_window_seconds: int = 60

    enable_tracing: bool = False
    enable_langsmith: bool = False
    enable_metrics: bool = True

    default_roles: list[str] = Field(default_factory=lambda: ["support_agent"])
    seed_demo_knowledge: bool = True

    model_config = SettingsConfigDict(
        env_prefix="SUPPORT_COPILOT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
