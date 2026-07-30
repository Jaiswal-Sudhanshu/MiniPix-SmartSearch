"""Pydantic schemas for the /chat (RAG conversational) endpoint."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SourceCitation(BaseModel):
    source: str
    doc_type: str
    excerpt: str
    score: float


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    chat_id: Optional[str] = Field(default=None, description="Existing chat id, or omit to start a new conversation")
    top_k: Optional[int] = Field(default=None, ge=1, le=20)
    filters: Optional[dict] = Field(default=None, description="Optional metadata filters, e.g. {'genre': 'comedy'}")


class ChatResponse(BaseModel):
    chat_id: str
    answer: str
    sources: list[SourceCitation]
    grounded: bool = Field(description="False if the model could not find sufficient context to answer")


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    sources: dict
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatHistoryResponse(BaseModel):
    chat_id: str
    title: str
    messages: list[MessageResponse]
