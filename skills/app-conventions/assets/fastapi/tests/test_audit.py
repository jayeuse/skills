import uuid

from fastapi.testclient import TestClient
from sqlmodel import Session, col, select

from app.auth import CurrentUser, get_current_user
from app.main import app
from app.models.audit import AuditEvent
from app.models.note import Note

URL = "/api/v1/notes"


def create(client: TestClient) -> str:
    return str(client.post(URL, json={"title": "Plan"}).json()["id"])


def events(session: Session) -> list[AuditEvent]:
    statement = select(AuditEvent).order_by(col(AuditEvent.id))
    return list(session.exec(statement).all())


def test_delete_is_audited_with_who_what_and_request(
    client: TestClient, session: Session, user: CurrentUser
) -> None:
    note_id = create(client)

    response = client.delete(f"{URL}/{note_id}")

    event = events(session)[0]
    assert (event.action, event.outcome) == ("note.delete", "success")
    assert (event.actor_id, event.target_type) == (user.id, "note")
    assert str(event.target_id) == note_id
    assert event.request_id == response.headers["X-Request-ID"]
    assert event.changes == {"title": "Plan"}


def test_archive_is_audited_once(client: TestClient, session: Session) -> None:
    note_id = create(client)

    client.post(f"{URL}/{note_id}/archive")
    client.post(f"{URL}/{note_id}/archive")

    assert [e.action for e in events(session)] == ["note.archive"]


def test_a_refused_change_writes_no_success_event(
    client: TestClient, session: Session
) -> None:
    note_id = create(client)
    other = CurrentUser(id=uuid.uuid7())
    app.dependency_overrides[get_current_user] = lambda: other

    assert client.delete(f"{URL}/{note_id}").status_code == 404
    assert events(session) == []
    assert len(session.exec(select(Note)).all()) == 1
