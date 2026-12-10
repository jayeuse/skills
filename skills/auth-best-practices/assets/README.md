# Sign-in starter

Working sign-in for **FastAPI + SQLModel** (`fastapi/`) and **Next.js + TanStack Query** (`nextjs/`). The two sides work alone or together.

It expects a layered FastAPI app and a feature-folder Next.js app. In a project with another layout or stack, read it as a worked example and follow the references.

## What it does

| Area | Behavior |
|---|---|
| Passwords | Argon2id, 15 or more characters, small common-password list, no expiry |
| Sessions | Random token in a `__Host-` cookie, hash stored in the database, 60 minutes idle, 12 hours total |
| CSRF | Refuses changes from another origin |
| Sign-in | One message for every failure, growing delay after 5 failures |
| Accounts | An admin creates a user, then gives them a one-time code to set a password |
| Roles | `admin`, `member` |
| Audit | Sign-in, password, and account events in `audit_event` |
| Web | Sign in, sign out, set a password with a code, change password |

**Not included:** screens to manage users, email, multi-factor, SSO, a per-IP rate limit.

## Add the API part

1. Copy `fastapi/` over the project root. It **replaces** `app/auth.py`, `app/main.py`, `app/config.py`, `app/errors.py`, and `.env.example`. If the project changed them, merge instead.
2. In `app/models/__init__.py`, import the new tables:

   ```python
   from app.models.audit import AuditEvent
   from app.models.user import PasswordReset, User, UserSession
   ```

3. Add these names to `__all__` in the same file.
4. `uv add "pwdlib[argon2]"`
5. `uv run alembic upgrade head`
6. `uv run alembic revision --autogenerate -m "sign in"`, read the file, then `uv run alembic upgrade head`.
7. `uv run python -m app.create_admin`

## Add the web part

Copy `nextjs/` over the project root. It **replaces** `src/lib/query-client.ts` and `src/app/providers.tsx`.

The browser must reach the API on the web app's own origin (the starter's rewrite does this).

## Add a user

On the API's `/docs` page: sign in with `POST /api/v1/auth/login`, then `POST /api/v1/users`, then `POST /api/v1/users/{id}/password-reset`. Give the code to the user. It works once, for one hour.

Forgotten admin password: `uv run python -m app.create_admin --reset` on the server.

## Before real use

1. Set `PUBLIC_ORIGIN` to the web address, and serve over HTTPS.
2. Limit requests per IP on `/api/v1/auth/` at the proxy. The app limits per account only, and each attempt costs CPU.
3. Replace the short list in `app/security.py` (`COMMON`) with a large leaked-password list.
4. Let the application's database user only insert and read `audit_event`.
5. Know the limit of per-account delay: anyone who knows a username can keep it locked with a few requests an hour. If that matters, block the source at the proxy, or add multi-factor and a softer delay.
