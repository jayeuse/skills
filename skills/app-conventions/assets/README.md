# Lists and audit starter

Working filtering, sorting, and audit log for **FastAPI + SQLModel** (`fastapi/`) and **Next.js + TanStack Query** (`nextjs/`), on the example `note` resource.

It expects a layered FastAPI app and a feature-folder Next.js app. In a project with another layout or stack, read it as a worked example and follow the references.

## What it does

| Part | Behavior |
|---|---|
| API list | `q`, `archived`, `created_after`, `created_before`, `sort` (allowlisted), on top of `limit` and `offset` |
| API audit | `audit.record(...)` writes in the same transaction; note archive and delete use it |
| Web list | Search, show, and sort kept in the URL; separate "nothing yet" and "nothing matches" |

The other conventions (errors, request ID, pagination) are already in the framework starters.

## Add the API part

1. Copy `fastapi/` over the project root. It **replaces** `app/routers/note.py` and `app/services/note.py`.
2. In `app/models/__init__.py`, import the table and add it to `__all__`:

   ```python
   from app.models.audit import AuditEvent
   ```

3. `uv run alembic upgrade head`
4. `uv run alembic revision --autogenerate -m "audit log"`, read the file, then `uv run alembic upgrade head`.

If a sign-in starter is already there, the table exists and `app/audit.py` is the same file: skip steps 2 to 4.

## Add the web part

Copy `nextjs/` over the project root. It **replaces** the note list, its API call, and its query keys.

## For your own resource

Copy the pattern: a `...ListParams` model with a sort allowlist, ownership as the first condition, the same conditions for rows and count, `id` as the last sort key.

## Before real use

Add indexes for the filters and sorts that real data makes slow. `q` uses a plain `LIKE`, which scans the table.
