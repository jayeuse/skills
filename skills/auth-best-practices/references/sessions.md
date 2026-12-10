# Sessions, cookies, CSRF

## The session

1. At sign-in, create a new random token of at least 128 bits (256 is easy) from a secure generator.
2. Store only its hash (SHA-256 is enough for a random value), with user, expiry, and last use.
3. The token means nothing by itself. All data stays on the server.
4. Never accept a token the server did not create, and never put one in a URL.

## The cookie

`__Host-session; Secure; HttpOnly; SameSite=Lax; Path=/`

1. No `Domain`. The `__Host-` prefix makes the browser enforce this and `Secure`.
2. `HttpOnly` keeps scripts from reading it. Never use browser storage.
3. `Lax` lets a link from an email arrive signed in; `Strict` does not.
4. Some browsers drop `Secure` cookies on plain `http://localhost`. Make that a development-only setting.

## Lifetime

1. Enforce an idle limit and a total limit on the server. Default 60 minutes and 12 hours.
2. NIST's ceilings: 30 days in total for single-factor sign-in; 24 hours total and 1 hour idle for multi-factor assurance. High-value apps use much shorter idle times.
3. Issue a new token at sign-in and after a password change.
4. End all of a user's sessions on password reset or change, disabling, and role change.
5. Logout deletes the server record, then clears the cookie.
6. Send `Cache-Control: no-store` on sign-in and account responses.

## CSRF

Cookies are sent automatically, so another site can try to act as the user.

1. Use the framework's CSRF protection if it has one.
2. Otherwise, for every method that is not `GET`, `HEAD`, or `OPTIONS`:
   - if `Sec-Fetch-Site` is present, allow only `same-origin` or `none`;
   - else if `Origin` is present, it must equal the app's public origin;
   - a request with neither did not come from a browser page.
3. `SameSite` is a second layer, not the defense.
4. `GET` never changes state.
5. Configure the public origin. Behind a proxy, `Host` may be rewritten, and plain `http` on a network sends no `Sec-Fetch-Site`.

   Wrong: trust `SameSite=Lax` alone, or accept `same-site` (any subdomain)
   Correct: refuse everything that is not this origin

## Tokens for other clients

Mobile apps and other services use short-lived tokens in the `Authorization` header, which need no CSRF protection. For JWTs: check signature with an allowed algorithm list, `iss`, `aud`, and `exp`; put nothing secret inside; plan how to revoke.

## In the frontend

Never hide the page behind a "checking your session" screen. Show it, and switch to sign-in when the server says the session is gone. Clear cached data when the user changes.
