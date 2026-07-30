"""Movie repository - structured browsing/filtering against PostgreSQL."""
from sqlalchemy import String, cast
from sqlalchemy.orm import Session

from app.models.movie import Movie


class MovieRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_movies(
        self,
        page: int = 1,
        page_size: int = 20,
        genre: str | None = None,
        language: str | None = None,
        min_year: int | None = None,
    ) -> tuple[list[Movie], int]:
        query = self.db.query(Movie)

        if genre:
            query = query.filter(cast(Movie.genres, String).ilike(f"%{genre}%"))
        if language:
            query = query.filter(Movie.language.ilike(language))
        if min_year:
            query = query.filter(Movie.release_year >= min_year)

        total = query.count()
        items = query.order_by(Movie.release_year.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    def get_by_external_id(self, external_id: str) -> Movie | None:
        return self.db.query(Movie).filter(Movie.external_id == external_id).first()

    def bulk_upsert(self, movies_data: list[dict]) -> int:
        """Used by the data-seeding script to load /data/movies.json into Postgres."""
        count = 0
        for data in movies_data:
            existing = self.get_by_external_id(data["external_id"])
            if existing:
                for key, value in data.items():
                    setattr(existing, key, value)
            else:
                self.db.add(Movie(**data))
                count += 1
        self.db.commit()
        return count
