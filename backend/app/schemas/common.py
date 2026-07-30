"""Shared/miscellaneous schemas: FAQ browsing, ingestion, health check."""
from datetime import datetime

from pydantic import BaseModel


class FAQItem(BaseModel):
    question: str
    answer: str
    category: str


class FAQListResponse(BaseModel):
    items: list[FAQItem]


class IngestResponse(BaseModel):
    documents_processed: int
    chunks_created: int
    collection_name: str
    details: list[dict]


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    database: str
    redis: str
    vector_store: str
    llm_provider: str
