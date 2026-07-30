"""
LLM client factory.

Design goal (explicit requirement): swapping the LLM from OpenAI GPT-5 to a
self-hosted Llama model must require ZERO changes anywhere else in the
codebase - only `LLM_PROVIDER` (and related env vars) change.

This works because:
  - `ChatOpenAI` is used for both providers. OpenAI's API is used for
    "openai"; for "llama" we point `base_url` at any OpenAI-compatible
    inference server (vLLM, Ollama, TGI, LM Studio, etc), which is the
    standard way to self-host Llama today.
  - Every caller in the app depends only on `get_llm()` -> a LangChain
    `BaseChatModel`, never on `ChatOpenAI` directly.
"""
from functools import lru_cache

from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from app.core.config import settings
from app.core.logging_config import logger


@lru_cache
def get_llm() -> BaseChatModel:
    if settings.LLM_PROVIDER == "openai":
        logger.info(f"Initializing LLM provider=openai model={settings.OPENAI_MODEL_NAME}")
        return ChatOpenAI(
            model=settings.OPENAI_MODEL_NAME,
            api_key=settings.OPENAI_API_KEY,
            temperature=settings.LLM_TEMPERATURE,
            max_tokens=settings.LLM_MAX_TOKENS,
        )

    if settings.LLM_PROVIDER == "llama":
        logger.info(f"Initializing LLM provider=llama model={settings.LLAMA_MODEL_NAME} base_url={settings.LLAMA_BASE_URL}")
        return ChatOpenAI(
            model=settings.LLAMA_MODEL_NAME,
            api_key="not-needed",  # most local servers ignore this
            base_url=settings.LLAMA_BASE_URL,
            temperature=settings.LLM_TEMPERATURE,
            max_tokens=settings.LLM_MAX_TOKENS,
        )

    raise ValueError(f"Unsupported LLM_PROVIDER: {settings.LLM_PROVIDER}")
