import uuid
from collections.abc import Sequence

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, func, select

from app.auth import CurrentUser
from app.errors import ConflictError, NotFoundError
from app.models.base import utc_now
from app.models.note import Note, NoteCreate, NoteUpdate
from app.models.page import PageParams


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
    session: Session, user: CurrentUser, page: PageParams
) -> tuple[Sequence[Note], int]:
    owned = col(Note.owner_id) == user.id
    statement = (
        select(Note)
        .where(owned)
        .order_by(col(Note.created_at).desc(), col(Note.id))  # id breaks ties
        .offset(page.offset)
        .limit(page.limit)
    )
    total = session.exec(select(func.count()).select_from(Note).where(owned)).one()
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
    return _save(session, note)


def delete_note(session: Session, user: CurrentUser, note_id: uuid.UUID) -> None:
    session.delete(get_note(session, user, note_id))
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
