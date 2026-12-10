import pytest
from fastapi.testclient import TestClient

from app.auth import get_current_user
from app.main import app


def test_request_unhandled_error_hides_detail_and_logs_request_id(
    anonymous_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    def fail() -> None:
        raise RuntimeError("secret internals")

    app.dependency_overrides[get_current_user] = fail
    response = anonymous_client.get("/api/v1/notes")

    assert response.status_code == 500
    assert "secret" not in response.text
    request_id = response.json()["request_id"]
    assert response.headers.get_list("X-Request-ID") == [request_id]
    record = next(r for r in caplog.records if r.message == "Unhandled error")
    assert getattr(record, "request_id", None) == request_id


def test_request_app_error_log_has_request_id(
    anonymous_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    response = anonymous_client.get("/api/v1/notes")

    record = next(r for r in caplog.records if r.name == "app.errors")
    assert getattr(record, "request_id", None) == response.json()["request_id"]
