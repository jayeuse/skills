---
name: fastapi-best-practices
description: "Build or review SQLModel-first FastAPI apps with fixed conventions, a starter project, layered architecture, auth enforcement, RFC 7807 errors, and pytest tests. Use when creating a FastAPI project, or creating, refactoring, or reviewing FastAPI routes, SQLModel models, sessions, queries, relationships, dependencies, services, authorization, exception handlers, or tests. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "fastapi/sqlmodel official skill (MIT)"
    - "SQLModel 0.0.50 docs (MIT)"
    - "affaan-m/ecc fastapi-patterns (MIT)"
    - "vstorm-co/production-stack-skills production-fastapi (MIT)"
    - "fastapi/fastapi official skill (MIT)"
---

# FastAPI Best Practices

Keep every FastAPI project looking the same. SQLModel is both the ORM and the API schema layer. `assets/starter/` is the canonical code. The project's code and `AGENTS.md` win over this skill.

## STOP: read the references first

**This page alone is not enough for any task.** Before your first edit, command, or answer about the task:

1. Load the Python language skill and follow its own reading gate. Types, errors, logging, and tooling live there, not here.
2. Find **every** row below that matches. Usually several do.
3. Open each of those files now, in full. What you remember about the topic does not count.
4. Write `References read: <files>` before your first change, including the Python ones.
5. If a file or skill cannot be opened, stop and say so. Do not continue without it.

The language skill is required. Any other neighbouring skill is optional: if it is not installed, or does not match this stack, say so and follow the project.

| If the task involves | Read |
|---|---|
| Error format, list filtering or sorting, logging, audit, retries, config | also an app conventions skill, if installed |
| Sign-in, sessions, passwords, roles | also a sign-in skill, if installed |
| Models, relationships, queries, pagination, datetimes, migrations, services | `references/models-and-queries.md` and `assets/starter/app/{models,services}/` |
| Routes, errors, logging, middleware, security settings | `references/api-and-errors.md` and `assets/starter/app/{routers/note.py,errors.py}` |
| Any route or query on user data, login, permissions, passwords | `references/auth.md` and `assets/starter/app/auth.py` |
| Writing or fixing tests | `references/testing.md` and `assets/starter/tests/` |
| A project that already uses `AsyncSession` | `references/async.md` |
| A new project | all of the above except `async.md`, and `assets/starter/README.md` |
| Schema or data changes on a real database | also load a database skill, if installed |
| A response, status, or error that a client reads | update the client's types and tests in the same task, with its skill if there is one |

   Wrong: add an `invoice` route from memory
   Correct: `References read: models-and-queries.md, api-and-errors.md, auth.md, testing.md`, then write it

## When to use

**Use when:** starting, building, refactoring, or reviewing a FastAPI app that uses SQLModel.

**Do not use when:** the project uses Django, Flask, or SQLAlchemy without SQLModel; the task is only deployment or migration design (use the skill for that topic).

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Layout, naming, SQLModel models, queries | Migration safety, data backfills, engine behavior (database skill) |
| Routes, error contract, authorization checks | Login method, identity provider, roles (project decision) |
| Service transactions and tests | Images, CI/CD, releases, servers (deployment skill) |

## Skill instructions

### Conventions

Apply these to new projects. In an existing project, follow its conventions and do not convert them unasked.

| Topic | Convention |
|---|---|
| Layout | `app/{models,services,routers}/`; no repository layer |
| Files | The same singular name in each folder: `models/note.py`, `services/note.py`, `routers/note.py` |
| Functions | `create_note`, `get_note`, `list_notes`, `update_note`, `delete_note`; services are module functions |
| URLs | Plural kebab-case under `/api/v1`, no trailing slash; actions as `POST /notes/{note_id}/archive` |
| Tables | Inherit `TableBase`: UUIDv7 `id` (`uuid.uuid7`), `created_at`, `updated_at` |
| Lists | `PageQuery` in, `Page[XPublic]` out; `limit` max 100, `offset`; unique tie-breaker in `order_by` |
| Deletes | Hard delete, unless the project needs history |
| Constraints | The naming convention in `models/base.py` |
| Tests | One file per resource: `tests/test_note.py` |

   Wrong: `routers/users.py`, `services/user_service.py`, `GET /api/v1/getUsers/`
   Correct: `routers/user.py`, `services/user.py`, `GET /api/v1/users`

### SQLModel and writes

1. Use SQLModel 0.0.50+ for new work (the starter needs Python 3.14 for `uuid.uuid7`). Do not upgrade as part of an unrelated task.
2. Import from `sqlmodel`. Do not use `declarative_base`, `Mapped`, `mapped_column`, `relationship()`, or `sessionmaker`.
3. Query with `session.exec(select(...))` and `session.get()`.
4. Split models: `XBase`, `X(XBase, TableBase, table=True)`, `XCreate`, `XUpdate`, `XPublic`. Never inherit from a table model.
5. Create with `X.model_validate(payload, update={...})`. Direct table-model construction skips validation.
6. Patch with `model_dump(exclude_unset=True)` and `sqlmodel_update()`. Unknown keys are silently ignored, so map input-only fields yourself.

   Wrong: `user.sqlmodel_update({"password": "new"})` (nothing changes)
   Correct: `user.sqlmodel_update(data, update={"hashed_password": hash_password(password)})`

### Layers and access

1. Keep routes thin. The service owns authorization and the transaction, and commits once.
2. Use a sync `Session` and `def` endpoints. Use async only when the project already does.
3. Require `CurrentUserDep` on every route that is not intentionally public.
4. Filter by owner or tenant in the query. Never take them from the request.
5. Return public models only, and one RFC 7807 error shape with a `request_id`.

   Wrong: `session.get(Note, note_id)` for a user's request (any user reads any note)
   Correct: `select(Note).where(Note.id == note_id, Note.owner_id == user.id)`

### Procedure

1. Read the matching references (top of this page).
2. New project: copy `assets/starter/` into the empty project folder (`cp -r <skill>/assets/starter/. <project>/`). Follow its `README.md`. Never copy it over existing code.
3. Existing project: read its `AGENTS.md`, `pyproject.toml`, and the code next to the change.
4. Run the Python skill's checks, and `alembic check` after a model change.

## Checklist

- [ ] `References read:` names every matching file, and each was opened in this task.
- [ ] The Python language skill's checklist passes.
- [ ] Names, URLs, and layout match the conventions, or the project's own.
- [ ] No `session.execute` or `.query()` in sync code.
- [ ] Each protected query is limited to the current user's data, with a test for another user.
- [ ] Public models hide secrets and internal fields.
- [ ] Each use case commits once, in the service.
- [ ] A model change has a migration.
