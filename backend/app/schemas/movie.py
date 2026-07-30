"""Pydantic schemas for movie browsing and semantic search endpoints."""
from typing import Optional

from pydantic import BaseModel


class MovieResponse(BaseModel):
    external_id: str
    title: str
    language: str
    genres: list[str]
    release_year: int
    rating: float
    description: str
    cast: list[str]
    director: str
    poster_url: str

    model_config = {"from_attributes": True}


class MovieListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[MovieResponse]


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    genre: Optional[str] = None
    language: Optional[str] = None
    min_year: Optional[int] = None


class SearchResultItem(BaseModel):
    content: str
    metadata: dict
    score: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]
