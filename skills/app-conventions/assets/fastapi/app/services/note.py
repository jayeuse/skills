import uuid
from collections.abc import Sequence

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, func, or_, select

from app import audit
from app.auth import CurrentUser
from app.errors import ConflictError, NotFoundError
from app.models.base import utc_now
from app.models.note import Note, NoteCreate, NoteUpdate
from app.models.note_list import NoteListParams


def create_note(session: Session, user: CurrentUser, payload: NoteCreate) -> Note:
    note = Note.model_validate(payload, update={"owner_id": user.id})
    return _save(session, note)


def get_note(session: Session, user: CurrentUser, note_id: uuid.UUID) -> Note:
    # Filter by owner in the query. Another user's note is "not found".
    statement = select(Note).where(Note.id == note_id, Note.owner_id == user.id)
    note = session.exec(statement).first()
    if note is None:
        raise NotFoundError("Note not found.")
    return note


def list_notes(
    session: Session, user: CurrentUser, params: NoteListParams
) -> tuple[Sequence[Note], int]:
    # Ownership first. Filters can only narrow it, for the rows and the count.
    conditions = [col(Note.owner_id) == user.id]
    if params.q:
        conditions.append(
            or_(
                col(Note.title).icontains(params.q, autoescape=True),
                col(Note.body).icontains(params.q, autoescape=True),
            )
        )
    if params.archived is not None:
        archived_at = col(Note.archived_at)
        conditions.append(
            archived_at.is_not(None) if params.archived else archived_at.is_(None)
        )
    if params.created_after is not None:
        conditions.append(col(Note.created_at) > params.created_after)
    if params.created_before is not None:
        conditions.append(col(Note.created_at) < params.created_before)

    columns = {
        "created_at": col(Note.created_at),
        "updated_at": col(Note.updated_at),
        "title": col(Note.title),
    }
    order = [
        columns[item.removeprefix("-")].desc()
        if item.startswith("-")
        else columns[item.removeprefix("-")].asc()
        for item in params.sort.split(",")
    ]
    statement = (
        select(Note)
        .where(*conditions)
        .order_by(*order, col(Note.id))  # id breaks ties
        .offset(params.offset)
        .limit(params.limit)
    )
    total = session.exec(
        select(func.count()).select_from(Note).where(*conditions)
    ).one()
    return session.exec(statement).all(), total


def update_note(
    session: Session, user: CurrentUser, note_id: uuid.UUID, payload: NoteUpdate
) -> Note:
    note = get_note(session, user, note_id)
    note.sqlmodel_update(payload.model_dump(exclude_unset=True))
    return _save(session, note)


def archive_note(session: Session, user: CurrentUser, note_id: uuid.UUID) -> Note:
    note = get_note(session, user, note_id)
    if note.archived_at is None:
        note.archived_at = utc_now()
        audit.record(
            session,
            "note.archive",
            actor_id=user.id,
            target_type="note",
            target_id=note.id,
        )
    return _save(session, note)


def delete_note(session: Session, user: CurrentUser, note_id: uuid.UUID) -> None:
    note = get_note(session, user, note_id)
    audit.record(
        session,
        "note.delete",
        actor_id=user.id,
        target_type="note",
        target_id=note.id,
        changes={"title": note.title},
    )
    session.delete(note)
    session.commit()


def _save(session: Session, note: Note) -> Note:
    session.add(note)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise ConflictError("A note with this title already exists.") from exc
    session.refresh(note)
    return note
