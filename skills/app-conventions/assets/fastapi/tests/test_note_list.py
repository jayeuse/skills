import uuid
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app.auth import CurrentUser, get_current_user
from app.main import app
from app.models.base import utc_now

URL = "/api/v1/notes"


def create(client: TestClient, title: str, body: str = "") -> str:
    response = client.post(URL, json={"title": title, "body": body})
    assert response.status_code == 201, response.text
    return str(response.json()["id"])


def titles(client: TestClient, query: str = "") -> list[str]:
    response = client.get(f"{URL}?{query}")
    assert response.status_code == 200, response.text
    return [str(note["title"]) for note in response.json()["items"]]


def test_sort_by_an_allowed_field(client: TestClient) -> None:
    for title in ("b", "a", "c"):
        create(client, title)

    assert titles(client, "sort=title") == ["a", "b", "c"]
    assert titles(client, "sort=-title") == ["c", "b", "a"]
    assert titles(client) == ["c", "a", "b"]  # newest first


@pytest.mark.parametrize("sort", ["owner_id", "title,title", "", "title;drop"])
def test_sort_outside_the_allowlist_returns_422(client: TestClient, sort: str) -> None:
    response = client.get(URL, params={"sort": sort})

    assert response.status_code == 422
    assert response.json()["errors"][0]["loc"] == ["query", "sort"]


def test_search_matches_title_or_text_and_counts_after_filtering(
    client: TestClient,
) -> None:
    create(client, "Budget", "yearly")
    create(client, "Trip", "budget for fuel")
    create(client, "Other")

    page = client.get(URL, params={"q": "BUDGET", "limit": 1}).json()

    assert page["total"] == 2
    assert len(page["items"]) == 1


def test_search_text_is_not_a_pattern(client: TestClient) -> None:
    create(client, "50% off")
    create(client, "500 off")

    assert titles(client, "q=50%25") == ["50% off"]


def test_filter_by_archived(client: TestClient) -> None:
    old = create(client, "old")
    create(client, "new")
    client.post(f"{URL}/{old}/archive")

    assert titles(client, "archived=true") == ["old"]
    assert titles(client, "archived=false") == ["new"]
    assert len(titles(client)) == 2


def test_filter_by_creation_time(client: TestClient) -> None:
    create(client, "now")
    later = (utc_now() + timedelta(hours=1)).isoformat()

    assert client.get(URL, params={"created_after": later}).json()["total"] == 0
    assert client.get(URL, params={"created_before": later}).json()["total"] == 1
    # A time without a zone is ambiguous.
    naive = client.get(URL, params={"created_after": "2026-01-01T00:00:00"})
    assert naive.status_code == 422


def test_filters_never_widen_what_a_user_sees(client: TestClient) -> None:
    create(client, "Budget")
    other = CurrentUser(id=uuid.uuid7())
    app.dependency_overrides[get_current_user] = lambda: other

    assert client.get(URL, params={"q": "budget"}).json() == {"total": 0, "items": []}
