"""Health check endpoint - used by Docker/Kubernetes liveness & readiness probes."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.schemas.common import HealthResponse
from app.services.cache_service import ping as redis_ping

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)):
    """Report the status of every critical dependency: Postgres, Redis, vector store, LLM config."""
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as e:
        print("Database health error:", repr(e))
        db_status = "unreachable"

    redis_status = "ok" if redis_ping() else "unreachable"

    try:
        from app.rag.retriever.vector_store import get_vector_store

        get_vector_store()
        vector_status = "ok"
    except Exception as e:
       print("Vector store error:", repr(e))
       vector_status = "unreachable"

    return HealthResponse(
        status="ok" if db_status == "ok" else "degraded",
        timestamp=datetime.now(timezone.utc),
        database=db_status,
        redis=redis_status,
        vector_store=vector_status,
        llm_provider=settings.LLM_PROVIDER,
    )
