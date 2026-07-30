"""
Application configuration.

All configuration is sourced from environment variables (12-factor app
principle). Nothing sensitive is hard-coded. `.env.example` at the repo
root documents every variable a deployer must set.
"""
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings, validated at startup."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- General ---
    APP_NAME: str = "MiniPIX SmartSearch"
    APP_ENV: str = Field(default="development")  # development | staging | production
    DEBUG: bool = Field(default=False)
    API_V1_PREFIX: str = "/api/v1"

    # --- Security / Auth ---
    JWT_SECRET_KEY: str = Field(..., description="Secret used to sign JWTs. MUST be set via env var.")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    # --- CORS ---
    CORS_ORIGINS: List[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    # --- PostgreSQL ---
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "minipix"
    POSTGRES_USER: str = "minipix"
    POSTGRES_PASSWORD: str = "minipix"

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # --- Redis ---
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_TTL_SECONDS: int = 60 * 30  # 30 minutes cache for repeated queries

    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # --- Vector store (ChromaDB) ---
    CHROMA_PERSIST_DIR: str = "./storage/chroma"
    CHROMA_COLLECTION_NAME: str = "minipix_knowledge_base"

    # --- Embeddings ---
    EMBEDDING_MODEL_NAME: str = "BAAI/bge-base-en-v1.5"
    EMBEDDING_DEVICE: str = "cpu"

    # --- LLM ---
    LLM_PROVIDER: str = "openai"  # openai | llama (pluggable, see rag/llm/llm_client.py)
    OPENAI_API_KEY: str = Field(default="", description="Required when LLM_PROVIDER=openai")
    OPENAI_MODEL_NAME: str = "gpt-5"
    LLM_TEMPERATURE: float = 0.2
    LLM_MAX_TOKENS: int = 800

    # Local / self-hosted LLM (e.g. Llama served via an OpenAI-compatible
    # endpoint such as vLLM or Ollama). Swapping LLM_PROVIDER to "llama"
    # and pointing this at your inference server requires no code changes.
    LLAMA_BASE_URL: str = "http://localhost:11434/v1"
    LLAMA_MODEL_NAME: str = "llama3.1:8b"

    # --- RAG tuning ---
    RAG_TOP_K: int = 5
    RAG_CHUNK_SIZE: int = 500
    RAG_CHUNK_OVERLAP: int = 80
    RAG_SCORE_THRESHOLD: float = 0.3

    # --- Rate limiting ---
    RATE_LIMIT_PER_MINUTE: int = 60

    # --- Local storage ---
    LOCAL_STORAGE_DIR: str = "./storage/uploads"

    # --- Logging ---
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "./storage/logs"


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton - avoids re-parsing env on every call."""
    return Settings()


settings = get_settings()
