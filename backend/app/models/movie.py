"""
Movie metadata table.

Semantic search over movie *descriptions* happens in ChromaDB, but
structured browsing/filtering (genre, language, year, rating) is far
cheaper and more precise against a relational table. This model backs
GET /movies and GET /search's structured filters.
"""
import uuid
from datetime import datetime

from sqlalchemy import ARRAY, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Movie(Base):
    __tablename__ = "movie_metadata"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)  # e.g. "mv_0231"
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    genres: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    release_year: Mapped[int] = mapped_column(Integer, index=True)
    rating: Mapped[float] = mapped_column(Float, default=0.0)
    description: Mapped[str] = mapped_column(Text, default="")
    cast: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    director: Mapped[str] = mapped_column(String(255), default="")
    poster_url: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
