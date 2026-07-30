"""Movie browsing endpoint - structured filtering against PostgreSQL (not the vector store)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import MovieListResponse, MovieResponse

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.get("", response_model=MovieListResponse)
def list_movies(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    genre: str | None = None,
    language: str | None = None,
    min_year: int | None = None,
    db: Session = Depends(get_db),
):
    """Browse the movie catalog with pagination and optional structured filters."""
    repo = MovieRepository(db)
    items, total = repo.list_movies(page=page, page_size=page_size, genre=genre, language=language, min_year=min_year)
    return MovieListResponse(
        total=total, page=page, page_size=page_size, items=[MovieResponse.model_validate(m) for m in items]
    )


@router.get("/{external_id}", response_model=MovieResponse)
def get_movie(external_id: str, db: Session = Depends(get_db)):
    """Fetch a single movie by its external id (e.g. 'mv_0231')."""
    repo = MovieRepository(db)
    movie = repo.get_by_external_id(external_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return MovieResponse.model_validate(movie)
