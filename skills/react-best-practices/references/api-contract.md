# API contract

The API owns the contract. This file says what the frontend does with it. If the real API differs, follow the API and tell the user.

## Shapes

| The API | The frontend |
|---|---|
| `models/note.py`, `routers/note.py` | `features/note/` |
| `get_note`, `list_notes`, `create_note`, `update_note`, `delete_note` | `getNote`, `listNotes`, `createNote`, `updateNote`, `deleteNote` |
| Actions: `POST /notes/{id}/archive` | `archiveNote` |
| `NotePublic` | One Zod schema, with no field the API does not send |
| UUIDv7 `id` | `z.uuid()`, treated as opaque |
| UTC datetimes | `z.iso.datetime({ offset: true })`, shown with `LocalTime`. A date without a time stays a `YYYY-MM-DD` string, never a `Date` |
| Money as decimal or minor units | Keep the string or integer. No float arithmetic |
| `{ total, items }`, `limit` up to 100, `offset` | `pageSchema`, page number in the URL |
| Search, sort, filter | Sent as API parameters. Never applied to one page of results |
| Create limits | Mirrored in Zod to help the user. The API decides |
| Update rejects `null` | `PATCH` only the changed fields |
| Owner, tenant, role set by the server | Never sent in a request |
| Hard delete | Ask before sending it |

## Errors

| Status | Show |
|---|---|
| 401 | Hide the user's data and ask them to sign in |
| 403 | They do not have access |
| 404 | Not found. This also means "not yours": use the same words |
| 409 | The API's `detail`, with their input kept |
| 422 | Each entry of `errors` next to its field |
| 429 | Ask them to wait. Do not retry automatically |
| 500, 503 | A general message, the `request_id`, and a retry |

## Writes and sessions

1. Do not retry writes automatically. Send an idempotency key if the API defines one.
2. The login method is a project decision, as in the API skill. Add what it needs (such as a CSRF header) in `lib/api.ts` only.
3. A change to a response, status, or error updates the schema, the mocks, and the tests in the same task.

   Wrong: `createNote({ title, owner_id: user.id })`
   Correct: `createNote({ title, body })`, and the API sets the owner
