from typing import Annotated

from fastapi import Query
from sqlmodel import Field, SQLModel


class PageParams(SQLModel):
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


PageQuery = Annotated[PageParams, Query()]


class Page[T](SQLModel):
    total: int
    items: list[T]
