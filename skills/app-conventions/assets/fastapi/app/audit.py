import uuid
from typing import Literal

from sqlmodel import Session

from app.log import request_id_var
from app.models.audit import AuditEvent


def record(
    session: Session,
    action: str,
    *,
    actor_id: uuid.UUID | None = None,
    target_type: str | None = None,
    target_id: uuid.UUID | None = None,
    outcome: Literal["success", "failure"] = "success",
    changes: dict[str, object] | None = None,
) -> None:
    """Add an event to the caller's transaction, so change and record stay together.

    `changes` holds only fields you chose to keep. Never pass secrets.
    """
    session.add(
        AuditEvent(
            action=action,
            actor_id=actor_id,
            target_type=target_type,
            target_id=target_id,
            outcome=outcome,
            request_id=request_id_var.get(),
            changes=changes,
        )
    )
