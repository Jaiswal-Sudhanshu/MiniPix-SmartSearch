"""Ingestion endpoint - (re)builds the vector store from /data sources. Admin-only."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.middleware.auth_dependency import get_current_user
from app.models.user import User
from app.rag.ingestion import ingest_all
from app.schemas.common import IngestResponse

router = APIRouter(prefix="/ingest", tags=["Ingestion"])


@router.post("", response_model=IngestResponse)
def trigger_ingestion(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Run the RAG ingestion pipeline: load all data sources, clean, chunk,
    embed, and upsert into ChromaDB. Restricted to admin users since it can
    be a heavy operation and mutates the shared knowledge base.
    """
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required")

    result = ingest_all(db)
    return IngestResponse(
        documents_processed=result["documents_processed"],
        chunks_created=result["chunks_created"],
        collection_name="minipix_knowledge_base",
        details=result["details"],
    )
