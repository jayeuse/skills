# API contract

## URLs and methods

1. Plural nouns, kebab-case, under `/api/v1`: `/api/v1/purchase-orders`.
2. Actions that are not create, read, update, delete: `POST /orders/{id}/cancel`.
3. `GET` never changes anything. `PATCH` changes only the fields sent.

## Status codes

| Code | When |
|---|---|
| 200 / 201 / 204 | Done / created / done with no body |
| 202 | Accepted for later work |
| 400 | The request cannot be parsed |
| 401 | Not signed in |
| 403 | Signed in, may see it, may not do it |
| 404 | Does not exist, **or the caller may not see it** |
| 409 | Conflicts with current data (duplicate, changed meanwhile) |
| 413 / 415 | Body too large / wrong content type |
| 422 | Parsed, but invalid |
| 429 | Too many requests, with `Retry-After` |
| 500 / 503 | Our fault / try again later |

Never 200 with an error inside.

## Error body

Media type `application/problem+json` (RFC 9457, which replaces 7807).

```json
{
  "type": "/errors/validation_error",
  "title": "Unprocessable Content",
  "status": 422,
  "detail": "Invalid request.",
  "instance": "/api/v1/notes",
  "request_id": "0192...",
  "errors": [{"loc": ["body", "title"], "msg": "Field required", "type": "missing"}]
}
```

1. Clients branch on `status` and `type`, never on the text of `detail`.
2. `detail` helps the user fix it. No stack traces, SQL, file paths, or internal names.
3. `errors` names fields so a form can mark them. Never echo the rejected value.
4. Raise domain errors where the rule lives, and turn them into this body in one place.

## Data shapes

1. Separate input and output shapes. Never return a database row.
2. The server sets `id`, owner, role, and timestamps. Never accept them from a request.
3. Money: integer minor units or a decimal string, never a floating-point number. Send the currency.
4. Times: RFC 3339 with `Z`. A calendar date is `YYYY-MM-DD`, with no time zone.
5. Enumerations: stable lowercase strings. Labels shown to users are separate.
6. `PATCH`: a missing field is unchanged. `null` clears it, only where empty is allowed.
7. Unknown input fields are rejected or ignored, never stored.

## Changing an API

1. Adding an optional field or a new endpoint is safe. Renaming, removing, retyping, or tightening validation is not.
2. To rename: return both, move the clients, remove the old one in a later release.
3. A new `/v2` only when a break cannot be done in steps.

   Wrong: change `name` to `title` in one release
   Correct: send both until no client reads `name`
