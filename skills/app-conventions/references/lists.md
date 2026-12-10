# Lists: pagination, filtering, sorting

Every list is bounded from the first release. Adding pagination later breaks clients.

## Pagination

Request `?limit=20&offset=40`. Response `{"total": 134, "items": [...]}`.

1. Default 20, maximum 100. Over the maximum or below zero: 422.
2. A page past the end is 200 with an empty list.
3. `total` counts the rows **after** filtering.

| Use cursors instead when | Shape |
|---|---|
| Rows are very many and users scroll deep, or new rows arrive while they read (feeds, logs) | `?limit=20&cursor=...` and `{"items": [...], "next_cursor": null}` |

A cursor is opaque and URL-safe, belongs to one sort order, and grants no access. Pick one style per list and keep it.

## Sorting

1. One parameter: `?sort=-created_at,title`. A leading `-` means descending.
2. Only fields on an allowlist. Anything else: 422. Never put the text into a query.
3. Always add a unique last key (usually `id`), or pages repeat and skip rows.
4. State the default order.

## Filtering

1. One parameter per field: `?status=open&owner_id=...`.
2. Repeat a parameter for "any of": `?status=open&status=done`.
3. Ranges: `?created_after=...&created_before=...`.
4. Free text: `q`, kept apart from field filters.
5. Same names on every list. Invalid values: 422.
6. No custom query language until users need combinations these cannot express.

   Wrong: `?where=status='open' OR 1=1`, or a different parameter name on each endpoint
   Correct: `?status=open&sort=-created_at&limit=20`

## Access

Apply the owner or tenant condition in the query itself, to the rows **and** the count, then filters on top. A filter can narrow what a user sees, never widen it.

## In the frontend

Keep page, filters, and sort in the URL, so reload and sharing work. Go back to the first page when a filter changes. Show distinct empty states for "nothing yet" and "nothing matches".

## Cost

Each sortable or filterable field needs a thought about its index. `total` on a very large table is slow; say so and drop it rather than serve a wrong number.
