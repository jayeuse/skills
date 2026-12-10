# Next.js (App Router)

Check the installed version and its docs in `node_modules/next/dist/docs/`.

## Server and client

1. Components are Server Components by default. Put `"use client"` on the smallest interactive part, not on a page or layout.
2. Everything a client file imports ships to the browser. To nest server content inside a client component, pass it as `children`.
3. Props that cross the boundary must be serializable. Pass only the fields used: they are visible in the page source.
4. Mark modules that use secrets with `import "server-only"`.
5. Do not keep request or user data in module-level variables on the server. Concurrent requests share them.

## Routes

1. `params` and `searchParams` are promises. Await them, then validate.
2. `useSearchParams` needs a `<Suspense>` boundary.
3. Add `error.tsx` and `not-found.tsx`. Error boundaries do not catch errors in event handlers or async callbacks.
4. `proxy.ts` (formerly `middleware.ts`) is not the authorization layer. Check access where data is read or changed.
5. Rewrites are fixed at build time.

## Server Actions and caching

1. This stack sends mutations to the API. Do not add a Server Action that only duplicates an endpoint.
2. A Server Action is a public POST endpoint. Authenticate, authorize, and validate inside it, and return only what the UI needs.
3. Never cache one user's data under a key that omits the user.
4. If `cacheComponents` is on, read that section of the docs before adding `use cache`.

   Wrong: `"use client"` at the top of `app/notes/page.tsx`
   Correct: a server page that renders `<NoteList />`, which is the client component
