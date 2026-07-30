"""
ChromaDB vector store factory.

A single persistent Chroma collection backs the whole knowledge base.
Metadata (doc_type, genres, language, release_year, ...) is stored
alongside every chunk so the retriever can apply structured pre-filters in
addition to semantic similarity.
"""
import os
from functools import lru_cache

from langchain_chroma import Chroma

from app.core.config import settings
from app.core.logging_config import logger
from app.rag.embeddings.embedding_service import get_embedding_model


@lru_cache
def get_vector_store() -> Chroma:
    os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
    logger.info(f"Connecting to Chroma collection '{settings.CHROMA_COLLECTION_NAME}' at {settings.CHROMA_PERSIST_DIR}")
    return Chroma(
        collection_name=settings.CHROMA_COLLECTION_NAME,
        embedding_function=get_embedding_model(),
        persist_directory=settings.CHROMA_PERSIST_DIR,
    )


def reset_vector_store() -> None:
    """Delete and recreate the collection. Used by re-ingestion / tests."""
    store = get_vector_store()
    store.delete_collection()
    get_vector_store.cache_clear()
    logger.warning("Vector store collection reset")
