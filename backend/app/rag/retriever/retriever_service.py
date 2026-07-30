"""
Retriever service.

Wraps Chroma's similarity search with:
  - configurable top-K
  - optional metadata pre-filtering (genre, language, doc_type, min_year)
  - a relevance-score cutoff, so we never pass irrelevant chunks to the LLM
    (this is what stops the assistant from hallucinating when the knowledge
    base genuinely doesn't have an answer)
"""
from dataclasses import dataclass

from app.core.config import settings
from app.core.logging_config import logger
from app.rag.retriever.vector_store import get_vector_store


@dataclass
class RetrievedChunk:
    content: str
    metadata: dict
    score: float  # similarity score, higher = more relevant (0..1)


def _build_chroma_filter(filters: dict | None) -> dict | None:
    """Translate our simple filter dict into Chroma's `where` clause syntax."""
    if not filters:
        return None

    clauses = []
    if filters.get("doc_type"):
        clauses.append({"doc_type": {"$eq": filters["doc_type"]}})
    if filters.get("genre"):
        clauses.append({"genres": {"$eq": filters["genre"]}})
    if filters.get("language"):
        clauses.append({"language": {"$eq": filters["language"]}})
    if filters.get("min_year"):
        clauses.append({"release_year": {"$gte": filters["min_year"]}})

    if not clauses:
        return None
    if len(clauses) == 1:
        return clauses[0]
    return {"$and": clauses}


def retrieve(query: str, top_k: int | None = None, filters: dict | None = None) -> list[RetrievedChunk]:
    """
    Run similarity search against the vector store and return chunks that
    clear the configured relevance threshold, ranked by score descending.
    """
    top_k = top_k or settings.RAG_TOP_K
    store = get_vector_store()
    where = _build_chroma_filter(filters)

    # Chroma returns (Document, distance) pairs; distance is cosine distance
    # (lower = more similar) since embeddings are normalized. We convert to
    # a similarity score in [0, 1] for a more intuitive threshold/API.
    raw_results = store.similarity_search_with_relevance_scores(query, k=top_k, filter=where)

    chunks = [
        RetrievedChunk(content=doc.page_content, metadata=doc.metadata, score=score)
        for doc, score in raw_results
        if score >= settings.RAG_SCORE_THRESHOLD
    ]

    logger.info(
        f"Retrieved {len(chunks)}/{len(raw_results)} chunks above threshold "
        f"{settings.RAG_SCORE_THRESHOLD} for query='{query[:60]}'"
    )
    return chunks
