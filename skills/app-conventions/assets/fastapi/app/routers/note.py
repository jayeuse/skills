import uuid

from fastapi import APIRouter, status

from app.auth import CurrentUserDep
from app.database import SessionDep
from app.models.note import Note, NoteCreate, NotePublic, NoteUpdate
from app.models.note_list import NoteListQuery
from app.models.page import Page
from app.services import note as note_service

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NotePublic, status_code=status.HTTP_201_CREATED)
def create_note(payload: NoteCreate, session: SessionDep, user: CurrentUserDep) -> Note:
    return note_service.create_note(session, user, payload)


@router.get("", response_model=Page[NotePublic])
def list_notes(
    params: NoteListQuery, session: SessionDep, user: CurrentUserDep
) -> Page[NotePublic]:
    notes, total = note_service.list_notes(session, user, params)
    items = [NotePublic.model_validate(note) for note in notes]
    return Page(total=total, items=items)


@router.get("/{note_id}", response_model=NotePublic)
def get_note(note_id: uuid.UUID, session: SessionDep, user: CurrentUserDep) -> Note:
    return note_service.get_note(session, user, note_id)


@router.patch("/{note_id}", response_model=NotePublic)
def update_note(
    note_id: uuid.UUID,
    payload: NoteUpdate,
    session: SessionDep,
    user: CurrentUserDep,
) -> Note:
    return note_service.update_note(session, user, note_id, payload)


@router.post("/{note_id}/archive", response_model=NotePublic)
def archive_note(note_id: uuid.UUID, session: SessionDep, user: CurrentUserDep) -> Note:
    return note_service.archive_note(session, user, note_id)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: uuid.UUID, session: SessionDep, user: CurrentUserDep) -> None:
    note_service.delete_note(session, user, note_id)
