# Authorization

Authentication says who. Authorization says what, and is checked on **every** request.

## Rules

1. Deny unless something allows it. A new route or resource starts closed.
2. Check the specific object, not only its type. Put the owner or tenant condition in the query, including lists, counts, searches, exports, and files.
3. The server sets owner, tenant, and role.
4. Read the user's role from the database on each request, so a change applies at once.
5. Ask one function ("may this user do this to that?"), not role names scattered through the code.
6. Background jobs, downloads, and webhooks need the same checks.
7. The frontend may hide what a user cannot do. That is convenience only.

   Wrong: `get(Invoice, id)` then show it
   Correct: `get(Invoice, id, owner = current_user)`, else 404

## Which model

| Need | Use |
|---|---|
| A few kinds of user | Roles: start with `admin` and `member` |
| "Own records", "my department's records" | Roles plus ownership or membership conditions |
| Rules on many attributes, or sharing between users | A policy layer; decide with the user first |

Do not build a permission editor until someone needs to change permissions without a release.

## Answers

| Case | Status |
|---|---|
| No valid session | 401 |
| May not see the object | 404 (do not reveal it exists) |
| May see it, may not do this | 403 |

Log refusals with the user and the action.
