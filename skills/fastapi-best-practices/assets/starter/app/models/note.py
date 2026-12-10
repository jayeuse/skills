import uuid
from datetime import datetime

from pydantic import field_validator
from sqlmodel import Field, SQLModel, UniqueConstraint

from app.models.base import TableBase


class NoteBase(SQLModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(default="", max_length=10_000)


class Note(NoteBase, TableBase, table=True):
    __table_args__ = (UniqueConstraint("owner_id", "title"),)

    owner_id: uuid.UUID = Field(index=True)
    archived_at: datetime | None = None


class NoteCreate(NoteBase):
    pass


class NoteUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    body: str | None = Field(default=None, max_length=10_000)

    @field_validator("title", "body")
    @classmethod
    def reject_null(cls, value: str | None) -> str:
        # Omit a field to keep it. These columns cannot be null.
        if value is None:
            raise ValueError("must not be null")
        return value


class NotePublic(NoteBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None
