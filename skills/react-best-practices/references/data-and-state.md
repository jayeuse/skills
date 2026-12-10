# Data and state

Canonical code: `assets/starter/src/lib/` and `src/features/note/`.

## Where state lives

| State | Home |
|---|---|
| Data from the API | TanStack Query cache |
| Page, filters, sort, selected tab | URL |
| Input being typed | The form |
| Open menu, toggle | `useState` in the nearest component |
| Theme, locale | Context |

Add a global store only if the project already has one.

## Queries

1. Define keys and `queryOptions` per feature. A key starts general and includes **every** variable the request uses.
2. Pass the `signal` to `fetch`.
3. Set a `staleTime` on purpose (the starter uses 30 s). Do not retry 4xx errors.
4. On the server, make a new `QueryClient` per request. A shared one leaks data between users.
5. For pages, keep the previous data while the next one loads.
6. If a refetch fails and old data exists, keep showing it.
7. Run independent requests in parallel. Several `useSuspenseQuery` calls in one component run one after another.
8. On sign-out, clear the query client. On 401, hide data already on screen and drop other cached pages (`lib/query-client.ts`).

## Mutations

1. After success, invalidate every affected key, and return that promise so the button stays pending.
2. Disable the trigger while pending.
3. Show the failure and keep the user's input.
4. Update optimistically only when the result is predictable: cancel the query, save the old value, restore it on error, then invalidate.

   Wrong: `const [notes, setNotes] = useState(data.items);`
   Correct: render `data.items`, and change it through a mutation
