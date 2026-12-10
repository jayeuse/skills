"""What the note list accepts: filters and an allowlisted sort."""

from typing import Annotated

from fastapi import Query
from pydantic import AwareDatetime, field_validator
from sqlmodel import Field

from app.models.page import PageParams

SORT_FIELDS = ("created_at", "updated_at", "title")


class NoteListParams(PageParams):
    q: str | None = Field(default=None, max_length=100)
    archived: bool | None = None
    created_after: AwareDatetime | None = None
    created_before: AwareDatetime | None = None
    sort: str = Field(default="-created_at", max_length=100)

    @field_validator("sort")
    @classmethod
    def known_fields_once(cls, value: str) -> str:
        names = [item.removeprefix("-") for item in value.split(",")]
        if len(set(names)) != len(names) or not set(names) <= set(SORT_FIELDS):
            allowed = ", ".join(SORT_FIELDS)
            raise ValueError(f"sort by {allowed}, each once; '-' means descending")
        return value


NoteListQuery = Annotated[NoteListParams, Query()]
