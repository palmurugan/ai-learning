from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/postgres"
    db_schema: str = "ai_learning"
    gemini_api_key: str = ""
    embedding_model: str = "gemini-embedding-001"
    # pgvector HNSW indexes support up to 2000 dims; gemini-embedding-001 defaults to 3072.
    embedding_dim: int = 768
    generation_model: str = "gemini-2.5-flash"
    # Cosine similarity (1 - cosine distance) a past ticket needs to be suggested.
    similarity_threshold: float = 0.75
    suggestion_top_k: int = 5
    # How many of the top matches are shown to the LLM as context.
    suggestion_context_k: int = 3


@lru_cache
def get_settings() -> Settings:
    return Settings()
