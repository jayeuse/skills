# Starter

Requires Python 3.14 or newer.

1. Copy `.env.example` to `.env`.
2. Run `uv sync`. Commit `uv.lock`.
3. Run `uv run alembic upgrade head`.
4. Run `uv run fastapi dev app/main.py`.

All note endpoints return 401 until you replace `get_current_user` in `app/auth.py`.

`note` is an example resource. Replace it with your first resource, and replace its migration.

## Checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
uv run alembic check
```

For Postgres, set `DATABASE_URL=postgresql+psycopg://user:password@host:5432/db`.

`GET /health` is public and checks the database. To deploy, use a deployment skill, if installed.
