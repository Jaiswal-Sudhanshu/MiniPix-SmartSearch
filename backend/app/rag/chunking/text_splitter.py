"""
Chunking strategy.

Uses LangChain's RecursiveCharacterTextSplitter, which tries to split on
paragraph -> sentence -> word boundaries in order, minimizing broken
sentences. Chunk size/overlap are centrally configured via Settings so they
can be tuned per-environment without code changes.
"""
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings
from app.core.logging_config import logger


def get_text_splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.RAG_CHUNK_SIZE,
        chunk_overlap=settings.RAG_CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )


def chunk_documents(documents: list[Document]) -> list[Document]:
    """
    Split documents into retrieval-sized chunks.

    Short documents (FAQs, subscription plans) are typically already under
    RAG_CHUNK_SIZE and pass through as a single chunk - this only matters
    for long-form content like the privacy policy / T&C sections.
    """
    splitter = get_text_splitter()
    chunks = splitter.split_documents(documents)
    logger.info(f"Split {len(documents)} documents into {len(chunks)} chunks")
    return chunks
