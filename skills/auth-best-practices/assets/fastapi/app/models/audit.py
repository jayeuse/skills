import uuid
from datetime import datetime

from sqlalchemy import JSON
from sqlmodel import Field, SQLModel

from app.models.base import utc_now


class AuditEvent(SQLModel, table=True):
    """Append only. No foreign keys: history outlives the rows it names."""

    __tablename__ = "audit_event"

    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    occurred_at: datetime = Field(default_factory=utc_now, index=True)
    actor_id: uuid.UUID | None = None
    action: str = Field(index=True, max_length=64)
    target_type: str | None = Field(default=None, max_length=64)
    target_id: uuid.UUID | None = Field(default=None, index=True)
    outcome: str = Field(default="success", max_length=16)
    request_id: str = Field(max_length=64)
    changes: dict[str, object] | None = Field(default=None, sa_type=JSON)
