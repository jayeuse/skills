import re
import unicodedata
import uuid
from collections.abc import Iterator
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response  # what the FastAPI test client returns
from sqlmodel import Session, select

from app.database import get_session
from app.main import app
from app.models.audit import AuditEvent
from app.models.base import utc_now
from app.models.user import PasswordReset, Role, User, UserSession
from app.services import auth as auth_service

PASSWORD = "a quiet lake holds the fog"
NEW_PASSWORD = "an entirely different long phrase"
LOGIN = "/api/v1/auth/login"
ME = "/api/v1/auth/me"
GENERIC = "Wrong username or password, or too many attempts. Try again later."


def new_client() -> TestClient:
    # https, because the session cookie is Secure.
    return TestClient(app, base_url="https://testserver", raise_server_exceptions=False)


@pytest.fixture
def web(session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: session
    yield new_client()
    app.dependency_overrides.clear()


def add_user(session: Session, username: str, role: Role = "member") -> User:
    return auth_service.create_user(session, username, PASSWORD, role)


def login(client: TestClient, username: str, password: str = PASSWORD) -> Response:
    return client.post(LOGIN, json={"username": username, "password": password})


def test_login_sets_a_protected_cookie_and_me_hides_the_hash(
    web: TestClient, session: Session
) -> None:
    add_user(session, "ana")

    response = login(web, "Ana ")

    assert response.status_code == 200
    cookie = response.headers["set-cookie"]
    assert cookie.startswith("__Host-session=")
    for flag in ("HttpOnly", "Secure", "SameSite=lax", "Path=/"):
        assert flag.lower() in cookie.lower()
    assert response.headers["cache-control"] == "no-store"
    me = web.get(ME).json()
    assert me["username"] == "ana"
    assert me["role"] == "member"
    assert "password_hash" not in me


def test_wrong_password_and_unknown_user_look_the_same(
    web: TestClient, session: Session
) -> None:
    add_user(session, "ana")

    wrong = login(web, "ana", "not the password at all")
    unknown = login(web, "nobody", "not the password at all")

    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json()["detail"] == unknown.json()["detail"] == GENERIC


def test_protected_routes_need_the_session(web: TestClient, session: Session) -> None:
    add_user(session, "ana")
    assert web.get("/api/v1/notes").status_code == 401

    login(web, "ana")

    assert web.get("/api/v1/notes").status_code == 200


def test_the_database_holds_only_a_hash_of_the_token(
    web: TestClient, session: Session
) -> None:
    add_user(session, "ana")
    login(web, "ana")

    token = web.cookies["__Host-session"]
    stored = session.exec(select(UserSession)).one()

    assert token not in stored.token_hash
    assert len(stored.token_hash) == 64


def test_logout_ends_the_session_on_the_server(
    web: TestClient, session: Session
) -> None:
    add_user(session, "ana")
    login(web, "ana")
    token = web.cookies["__Host-session"]

    assert web.post("/api/v1/auth/logout").status_code == 204

    replay = new_client()
    replay.cookies.set("__Host-session", token)
    assert replay.get(ME).status_code == 401


@pytest.mark.parametrize(
    ("field", "age"),
    [("last_seen_at", timedelta(minutes=61)), ("expires_at", timedelta(seconds=1))],
)
def test_idle_and_absolute_timeouts(
    web: TestClient, session: Session, field: str, age: timedelta
) -> None:
    add_user(session, "ana")
    login(web, "ana")
    stored = session.exec(select(UserSession)).one()
    setattr(stored, field, utc_now() - age)
    session.add(stored)
    session.commit()

    assert web.get(ME).status_code == 401


def test_repeated_failures_lock_the_account_for_a_while(
    web: TestClient, session: Session
) -> None:
    user = add_user(session, "ana")
    for _ in range(5):
        login(web, "ana", "wrong password wrong password")

    locked = login(web, "ana")

    assert locked.status_code == 401
    assert locked.json()["detail"] == GENERIC
    session.refresh(user)
    user.locked_until = utc_now() - timedelta(seconds=1)
    session.add(user)
    session.commit()
    assert login(web, "ana").status_code == 200


def test_changing_the_password_ends_other_sessions(
    web: TestClient, session: Session
) -> None:
    add_user(session, "ana")
    other = new_client()
    login(web, "ana")
    login(other, "ana")
    change = "/api/v1/auth/password"

    refused = web.post(
        change, json={"current_password": "wrong", "new_password": NEW_PASSWORD}
    )
    done = web.post(
        change, json={"current_password": PASSWORD, "new_password": NEW_PASSWORD}
    )

    assert refused.status_code == 403
    assert done.status_code == 204
    assert web.get(ME).status_code == 200
    assert other.get(ME).status_code == 401
    assert login(new_client(), "ana", NEW_PASSWORD).status_code == 200


@pytest.mark.parametrize(
    "password",
    [
        "too short",
        "ana ana ana ana ana",
        "a" * 20,
        "x" * 129,
        "Password Password 123",  # common
        "I love My-Service a lot",  # the app's own name
    ],
)
def test_weak_passwords_are_refused(
    web: TestClient, session: Session, password: str
) -> None:
    add_user(session, "ana")
    login(web, "ana")

    response = web.post(
        "/api/v1/auth/password",
        json={"current_password": PASSWORD, "new_password": password},
    )

    assert response.status_code == 422


def test_only_admins_manage_users(web: TestClient, session: Session) -> None:
    add_user(session, "boss", "admin")
    add_user(session, "ana")
    body = {"username": "ben", "role": "member"}

    login(web, "ana")
    assert web.post("/api/v1/users", json=body).status_code == 403
    assert web.get("/api/v1/users").status_code == 403

    login(web, "boss")
    created = web.post("/api/v1/users", json=body)
    assert created.status_code == 201
    assert "password_hash" not in created.json()
    assert web.post("/api/v1/users", json=body).status_code == 409
    assert web.get("/api/v1/users").json()["total"] == 3


def test_disabling_a_user_ends_their_sessions(
    web: TestClient, session: Session
) -> None:
    add_user(session, "boss", "admin")
    ana = add_user(session, "ana")
    theirs = new_client()
    login(theirs, "ana")
    login(web, "boss")

    web.patch(f"/api/v1/users/{ana.id}", json={"is_active": False})

    assert theirs.get(ME).status_code == 401
    assert login(theirs, "ana").status_code == 401


def test_admins_cannot_lock_themselves_out(web: TestClient, session: Session) -> None:
    boss = add_user(session, "boss", "admin")
    login(web, "boss")

    response = web.patch(f"/api/v1/users/{boss.id}", json={"role": "member"})

    assert response.status_code == 409


def test_a_reset_token_works_once_and_expires(
    web: TestClient, session: Session
) -> None:
    add_user(session, "boss", "admin")
    ana = add_user(session, "ana")
    theirs = new_client()
    login(theirs, "ana")
    login(web, "boss")
    token = web.post(f"/api/v1/users/{ana.id}/password-reset").json()["token"]
    reset = "/api/v1/auth/reset"
    body = {"token": token, "new_password": NEW_PASSWORD}

    assert new_client().post(reset, json=body).status_code == 204
    assert theirs.get(ME).status_code == 401
    assert new_client().post(reset, json=body).status_code == 401

    expired = web.post(f"/api/v1/users/{ana.id}/password-reset").json()["token"]
    row = session.exec(
        select(PasswordReset).where(PasswordReset.used_at == None)  # noqa: E711
    ).one()
    row.expires_at = utc_now() - timedelta(seconds=1)
    session.add(row)
    session.commit()
    body = {"token": expired, "new_password": NEW_PASSWORD}
    assert new_client().post(reset, json=body).status_code == 401


@pytest.mark.parametrize(
    ("headers", "status"),
    [
        ({"Sec-Fetch-Site": "cross-site"}, 403),
        ({"Sec-Fetch-Site": "same-site"}, 403),
        ({"Origin": "https://evil.example"}, 403),
        ({"Origin": "null"}, 403),
        ({"Sec-Fetch-Site": "same-origin"}, 200),
        ({"Origin": "https://testserver"}, 200),
    ],
)
def test_requests_from_other_sites_are_refused(
    web: TestClient, session: Session, headers: dict[str, str], status: int
) -> None:
    add_user(session, "ana")

    response = web.post(
        LOGIN, json={"username": "ana", "password": PASSWORD}, headers=headers
    )

    assert response.status_code == status


def test_security_events_are_recorded_without_secrets(
    web: TestClient, session: Session
) -> None:
    add_user(session, "ana")
    login(web, "ana", "a wrong guess that is long")
    login(web, "ana")

    events = session.exec(select(AuditEvent)).all()

    assert {(e.action, e.outcome) for e in events} >= {
        ("auth.login", "failure"),
        ("auth.login", "success"),
    }
    assert "wrong guess" not in str([e.model_dump() for e in events])


PUBLIC_ROUTES = {
    ("get", "/health"),
    ("post", "/api/v1/auth/login"),
    ("post", "/api/v1/auth/logout"),
    ("post", "/api/v1/auth/reset"),
}


def test_every_other_route_needs_a_session(web: TestClient) -> None:
    routes = [
        (method, path)
        for path, operations in app.openapi()["paths"].items()
        for method in operations
        if (method, path) not in PUBLIC_ROUTES
    ]
    assert len(routes) > 10

    for method, path in routes:
        url = re.sub(r"\{[^}]+\}", str(uuid.uuid7()), path)
        assert web.request(method, url, json={}).status_code == 401, (method, path)


def test_a_new_user_sets_their_own_password_with_a_code(
    web: TestClient, session: Session
) -> None:
    add_user(session, "boss", "admin")
    login(web, "boss")
    chosen = {"username": "ben", "password": "chosen by the admin, sadly"}

    ben = web.post("/api/v1/users", json=chosen).json()
    assert login(new_client(), "ben", chosen["password"]).status_code == 401

    issued = web.post(f"/api/v1/users/{ben['id']}/password-reset")
    assert issued.headers["cache-control"] == "no-store"
    body = {"token": issued.json()["token"], "new_password": NEW_PASSWORD}
    assert new_client().post("/api/v1/auth/reset", json=body).status_code == 204
    assert login(new_client(), "ben", NEW_PASSWORD).status_code == 200


def test_the_same_password_typed_two_ways_matches(
    web: TestClient, session: Session
) -> None:
    password = "café au lait every morning"
    auth_service.create_user(session, "ana", unicodedata.normalize("NFD", password))

    assert login(web, "ana", unicodedata.normalize("NFC", password)).status_code == 200


def test_role_changes_are_audited_with_before_and_after(
    web: TestClient, session: Session
) -> None:
    boss = add_user(session, "boss", "admin")
    ana = add_user(session, "ana")
    login(web, "boss")

    web.patch(f"/api/v1/users/{ana.id}", json={"role": "admin", "is_active": True})

    event = session.exec(
        select(AuditEvent).where(AuditEvent.action == "user.update")
    ).one()
    assert (event.actor_id, event.target_id) == (boss.id, ana.id)
    assert event.changes == {"role": ["member", "admin"]}
