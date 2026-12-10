# Auth

This file covers enforcement. The login method (session, JWT, identity provider) and the role model are project decisions: use what exists, and ask before adding or replacing it.

Canonical code: `assets/starter/app/auth.py` and `services/note.py`. `get_current_user` denies every request until the project implements it. Do not replace it with a fixed or fake user outside tests.

## Rules

1. Take `user: CurrentUserDep` on every route that is not intentionally public.
2. Authorize in the service. Put the owner or tenant filter in the query itself, including list and count queries.
3. Set owner, tenant, and role on the server. Do not put them in `XCreate` or `XUpdate`.
4. Return 401 for a missing or invalid identity, with `WWW-Authenticate` when the scheme defines it.
5. Return 404 for an object the user may not see.
6. Return 403 (`ForbiddenError`) when the user may see it but may not do the action.
7. Test each protected resource: no user, another user, and a forged `owner_id`.
8. With cookie sessions, protect requests that change data against CSRF, and tell the frontend what it must send.

   Wrong: `NoteCreate.owner_id: uuid.UUID`
   Correct: `Note.model_validate(payload, update={"owner_id": user.id})`

## Passwords

Only when the app stores passwords itself. Add `pwdlib[argon2]`.

```python
# app/security.py
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)
```

1. Give the same error for an unknown account and a wrong password, and verify against a dummy hash when the account is unknown.
2. Never log or return a password or hash.

   Wrong: `hashlib.sha256(password.encode()).hexdigest()`
   Correct: `hash_password(password)`
