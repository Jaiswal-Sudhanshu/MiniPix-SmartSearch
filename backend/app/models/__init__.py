"""ORM models. Import all models here so Base.metadata sees them for Alembic autogenerate."""
from app.models.user import User        # noqa: F401
from app.models.chat import Chat, Message  # noqa: F401
from app.models.document import Document   # noqa: F401
from app.models.movie import Movie          # noqa: F401
