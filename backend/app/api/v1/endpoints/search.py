"""
Semantic search endpoint.

Unlike /chat, this returns raw retrieved chunks with similarity scores and
does NOT call the LLM - useful for building custom UIs (e.g. a search
results page) or for debugging retrieval quality independent of generation.
"""
from fastapi import APIRouter

from app.rag.retriever.retriever_service import retrieve
from app.schemas.movie import SearchRequest, SearchResponse, SearchResultItem

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchResponse)
def semantic_search(payload: SearchRequest):
    """Run pure semantic similarity search against the knowledge base, with optional metadata filters."""
    filters = {}
    if payload.genre:
        filters["genre"] = payload.genre
    if payload.language:
        filters["language"] = payload.language
    if payload.min_year:
        filters["min_year"] = payload.min_year

    chunks = retrieve(payload.query, top_k=payload.top_k, filters=filters or None)
    return SearchResponse(
        query=payload.query,
        results=[SearchResultItem(content=c.content, metadata=c.metadata, score=round(c.score, 4)) for c in chunks],
    )
