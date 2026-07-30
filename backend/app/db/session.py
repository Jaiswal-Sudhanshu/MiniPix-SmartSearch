"""
SQLAlchemy engine/session management.

A single engine is created per process with connection pooling suitable for
a small-to-medium production deployment. `get_db` is a FastAPI dependency
that yields a session and guarantees it is closed after the request.
"""
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

print(
    "DATABASE_URL:",
    settings.DATABASE_URL.replace(settings.POSTGRES_PASSWORD, "******")
)

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    echo=settings.DEBUG,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


def get_db() -> Generator:
    """FastAPI dependency: yields a DB session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
