"""
CLI ingestion script.

Run this after `docker compose up` (or in a deploy pipeline) to populate
both:
  1. PostgreSQL `movie_metadata` table (structured browsing via /movies)
  2. ChromaDB vector store (semantic search/chat via /chat and /search)

Usage:
    python -m scripts.ingest_data
"""
import json
import os
import sys

# Allow running as `python scripts/ingest_data.py` from the backend/ dir.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.core.logging_config import logger  # noqa: E402
from app.db.session import Base, SessionLocal, engine  # noqa: E402
from app.rag.ingestion import ingest_all  # noqa: E402
from app.repositories.movie_repository import MovieRepository  # noqa: E402
import app.models  # noqa: E402  (ensures models are registered on Base.metadata)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def seed_movies_table(db) -> int:
    with open(os.path.join(DATA_DIR, "movies.json"), "r", encoding="utf-8") as f:
        movies = json.load(f)

    payload = [
        {
            "external_id": m["external_id"],
            "title": m["title"],
            "language": m["language"],
            "genres": m["genres"],
            "release_year": m["release_year"],
            "rating": m["rating"],
            "description": m["description"],
            "cast": m.get("cast", []),
            "director": m.get("director", ""),
            "poster_url": m.get("poster_url", ""),
        }
        for m in movies
    ]
    return MovieRepository(db).bulk_upsert(payload)


def main() -> None:
    logger.info("Creating database tables if they do not exist...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        logger.info("Seeding structured movie_metadata table...")
        inserted = seed_movies_table(db)
        logger.info(f"Seeded {inserted} new movies into PostgreSQL")

        logger.info("Running RAG ingestion pipeline into ChromaDB...")
        result = ingest_all(db)
        logger.info(f"Ingestion complete: {result}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
