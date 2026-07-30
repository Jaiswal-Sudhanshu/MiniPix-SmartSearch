"""
Document table - metadata registry for every source document ingested into
ChromaDB. Keeps the relational DB and the vector store in sync, and lets us
answer "what has been ingested / when / how many chunks" without touching
the vector store itself.
"""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_name: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g. "movies.json"
    doc_type: Mapped[str] = mapped_column(String(50), nullable=False)      # movie | faq | policy | plan | help
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    checksum: Mapped[str] = mapped_column(String(64), nullable=False)  # sha256 of source content, dedupe re-ingests
    ingested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
