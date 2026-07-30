"""
Embedding service.

Wraps the BAAI/bge-base-en-v1.5 embedding model using LangChain's
HuggingFaceEmbeddings.

This module exposes a singleton embedding model instance that is loaded
once per process. The returned object can be reused throughout the
application for indexing and retrieval.

Changing the embedding model in the future only requires updating this file.
"""

from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import settings
from app.core.logging_config import logger


@lru_cache(maxsize=1)
def get_embedding_model() -> HuggingFaceEmbeddings:
    """
    Load and cache the embedding model.

    Returns:
        HuggingFaceEmbeddings: Singleton embedding model instance.
    """

    logger.info(
        f"Loading embedding model: {settings.EMBEDDING_MODEL_NAME}"
    )

    embeddings = HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL_NAME,
        model_kwargs={
            "device": settings.EMBEDDING_DEVICE,
            "trust_remote_code": True,
        },
        encode_kwargs={
            "normalize_embeddings": True,
        },
    )

    logger.info("Embedding model loaded successfully.")

    return embeddings