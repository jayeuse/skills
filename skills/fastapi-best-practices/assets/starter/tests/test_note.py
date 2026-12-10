import uuid
from datetime import UTC, datetime

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.auth import CurrentUser, get_current_user
from app.main import app
from app.models.note import Note

URL = "/api/v1/notes"


def create(client: TestClient, title: str = "First") -> str:
    response = client.post(URL, json={"title": title})
    assert response.status_code == 201, response.text
    return str(response.json()["id"])


def test_create_note_sets_owner_from_current_user(
    client: TestClient, session: Session, user: CurrentUser
) -> None:
    payload = {"title": "First", "owner_id": str(uuid.uuid7())}
    response = client.post(URL, json=payload)

    assert response.status_code == 201
    assert "owner_id" not in response.json()
    assert session.exec(select(Note)).one().owner_id == user.id


def test_create_note_duplicate_title_returns_409(
    client: TestClient, session: Session
) -> None:
    create(client)
    response = client.post(URL, json={"title": "First"})

    assert response.status_code == 409
    assert response.json()["type"] == "/errors/conflict"
    assert len(session.exec(select(Note)).all()) == 1


def test_list_notes_pages_without_overlap(client: TestClient) -> None:
    ids = {create(client, title) for title in ("a", "b", "c")}
    first = client.get(URL, params={"limit": 2}).json()
    second = client.get(URL, params={"limit": 2, "offset": 2}).json()

    assert first["total"] == 3
    assert {n["id"] for n in first["items"] + second["items"]} == ids
    assert len(second["items"]) == 1


def test_list_notes_limit_over_maximum_returns_422(client: TestClient) -> None:
    assert client.get(URL, params={"limit": 101}).status_code == 422


def test_update_note_changes_only_sent_fields(
    client: TestClient, session: Session
) -> None:
    note_id = create(client)
    note = session.exec(select(Note)).one()
    note.updated_at = datetime(2000, 1, 1, tzinfo=UTC)
    session.add(note)
    session.commit()
    after = client.patch(f"{URL}/{note_id}", json={"body": "text"}).json()

    assert (after["title"], after["body"]) == ("First", "text")
    assert datetime.fromisoformat(after["updated_at"]).year > 2000


def test_update_note_null_title_returns_422(client: TestClient) -> None:
    note_id = create(client)
    response = client.patch(f"{URL}/{note_id}", json={"title": None})

    assert response.status_code == 422


def test_archive_note_twice_keeps_first_time(client: TestClient) -> None:
    note_id = create(client)
    first = client.post(f"{URL}/{note_id}/archive").json()
    second = client.post(f"{URL}/{note_id}/archive").json()

    assert first["archived_at"] is not None
    assert second["archived_at"] == first["archived_at"]


def test_delete_note_removes_row(client: TestClient, session: Session) -> None:
    note_id = create(client)

    assert client.delete(f"{URL}/{note_id}").status_code == 204
    assert session.exec(select(Note)).all() == []


def test_access_note_of_another_user_returns_404(
    client: TestClient, session: Session
) -> None:
    note_id = create(client)
    other = CurrentUser(id=uuid.uuid7())
    app.dependency_overrides[get_current_user] = lambda: other

    assert client.get(f"{URL}/{note_id}").status_code == 404
    assert client.patch(f"{URL}/{note_id}", json={"body": "x"}).status_code == 404
    assert client.post(f"{URL}/{note_id}/archive").status_code == 404
    assert client.delete(f"{URL}/{note_id}").status_code == 404
    assert client.get(URL).json() == {"total": 0, "items": []}
    note = session.exec(select(Note)).one()
    assert (note.body, note.archived_at) == ("", None)


def test_list_notes_without_user_returns_401(anonymous_client: TestClient) -> None:
    response = anonymous_client.get(URL)

    assert response.status_code == 401
    assert response.json()["request_id"] == response.headers["X-Request-ID"]
