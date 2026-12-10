import os

os.environ.setdefault("DATABASE_URL", "sqlite://")  # before app imports

import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlmodel import Session, SQLModel, StaticPool, create_engine

from app.auth import CurrentUser, get_current_user
from app.database import get_session
from app.main import app


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    # SQLite ignores foreign keys, including ondelete, unless enabled.
    event.listen(
        engine, "connect", lambda conn, _: conn.execute("PRAGMA foreign_keys=ON")
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def user() -> CurrentUser:
    return CurrentUser(id=uuid.uuid7())


@pytest.fixture
def anonymous_client(session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.clear()


@pytest.fixture
def client(anonymous_client: TestClient, user: CurrentUser) -> TestClient:
    app.dependency_overrides[get_current_user] = lambda: user
    return anonymous_client
