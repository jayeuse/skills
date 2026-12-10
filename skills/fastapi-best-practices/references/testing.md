# Testing

Canonical code in `assets/starter/tests/`: `conftest.py` (fixtures `session`, `user`, `client`, `anonymous_client`), `test_note.py`, `test_errors.py`.

1. Cover success and each expected failure: 401, 403, 404, 409, 422.
2. Assert the body and the database state.
3. Replace auth only through `app.dependency_overrides[get_current_user]`.
4. Keep SQLite foreign keys on, as `conftest.py` does, or `ondelete` never runs.
5. Use `with TestClient(app)` only when a test needs lifespan state.
6. Run production-database integration tests for constraints, JSONB, and migrations.

   Wrong: `assert response.status_code == 201` only
   Correct: status, body, and the stored row
