# Request lifecycle, transactions, settings, flags

## Order of one request

1. Give it a request ID.
2. Reject oversized bodies (at the proxy).
3. Identify the caller, and refuse cross-site changes.
4. Validate the input against a schema.
5. Authorize, with the owner condition in the query.
6. Do the work in one transaction.
7. Return the public shape, or one error body.

## Transactions

1. One database session per request or job; never shared between them.
2. The layer that holds the business rule owns the transaction and commits once.
3. Let constraints enforce integrity, and turn their errors into 409.
4. No network calls, email, or long computation inside a transaction.
5. Do outside effects after the commit. If one must not be lost, record it in the same transaction and send it from there (an outbox).
6. Two people editing the same thing: a version column, and 409 on a stale one.

   Wrong: save the order, call the payment service, then commit
   Correct: commit the order as `pending`, then call, then record the result

## Settings

1. From environment variables, into one typed object, validated at startup.
2. A missing required setting stops the start. No default for a secret.
3. Every setting appears in `.env.example`.
4. Code reads settings, not the environment name.

   Wrong: `if ENV == "prod": use_real_email()`
   Correct: `EMAIL_BACKEND=smtp` in that environment

## Feature flags

1. One boolean environment variable. Off means today's behavior.
2. Each flag has an owner and a removal date. Remove a release flag within weeks.
3. Test both states while both exist.
4. Check it in one place, not scattered through the code.
5. Who may use a feature is a **permission**, not a flag.
6. Per-user or gradual rollout needs a stored setting. Add it only when asked.
