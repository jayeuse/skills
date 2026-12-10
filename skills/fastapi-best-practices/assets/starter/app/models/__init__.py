# Import every table model here, so that Alembic and tests can see it.
from app.models.note import Note

__all__ = ["Note"]
