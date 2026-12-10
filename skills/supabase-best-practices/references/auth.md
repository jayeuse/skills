# Auth, keys, and sessions

## Keys

| Key | Where | Database role |
|---|---|---|
| `sb_publishable_...` | Browser, mobile app | `anon`, or `authenticated` with a signed-in user |
| `sb_secret_...` | Edge Functions, CI, trusted servers | `service_role`, bypasses RLS |

The legacy `anon` and `service_role` keys are deprecated in early 2027. Use a separate secret key per backend part. Send keys in the `apikey` header, not as `Authorization: Bearer`.

## Next.js

1. Install `@supabase/supabase-js` and `@supabase/ssr`. Pin versions and commit the lockfile.
2. Use `createBrowserClient` in browser code and `createServerClient` on the server, with `getAll` and `setAll` cookies. Make a new server client per request.
3. Refresh sessions in `proxy.ts` (`middleware.ts` up to Next.js 15, which never calls `proxy.ts`). Return the response that `setAll` built.
4. Do not let a CDN cache responses that set the session.

## Checking who the user is

| Need | Call |
|---|---|
| Protect a page or data | `getClaims()` (verifies the signature) |
| A fresh user record | `getUser()` (network call) |
| The raw tokens | `getSession()` |

   Wrong: authorize on the server with `getSession()`
   Correct: `getClaims()`, with RLS as the final check

## Rules

1. Use ES256 signing keys. Do not use HS256 in production.
2. Store roles in `app_metadata` or in a table. A token keeps old claims until it refreshes.
3. Deleting a user does not end existing access tokens. Sign out or revoke sessions first.
4. If you verify tokens yourself, use the JWKS endpoint `/auth/v1/.well-known/jwks.json`, fix the algorithm, and check the audience.

## Before launch

Use your own SMTP provider, turn on CAPTCHA for sign-up, sign-in, and password reset, and review Auth rate limits.

## Symptoms

| Symptom | Check |
|---|---|
| Users are signed out at random | The proxy file name and the returned response |
| A secret key gets 401 from a browser | Working as designed: move the call to the server |
