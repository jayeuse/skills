# Reliability: timeouts, retries, duplicates, limits, caching

## Timeouts

1. Every network call has a connect timeout and a total timeout. Library defaults are often "forever".
2. Choose from the dependency's real slow response times, with a margin.
3. An inner timeout is shorter than the caller's.

## Retries

1. Retry only calls that are safe to repeat: reads, or writes with an idempotency key.
2. Retry only temporary failures: connection errors, timeouts, 429, 502, 503, 504. Not other 4xx.
3. At most 3 attempts in total, exponential backoff with random jitter, and honor `Retry-After`.
4. Retry in **one** layer. Retries stacked in several layers multiply and flood a failing service.
5. Never retry inside a database transaction.

A timeout means the result is **unknown**, not failed.

## Duplicate requests

First make the operation naturally safe: a unique constraint, a `PUT`, a state change that does nothing the second time.

Use `Idempotency-Key` when a repeated `POST` would charge, order, send, or create something outside, and clients or queues can resend.

| Case | Response |
|---|---|
| Key required but missing | 400 |
| Same key, same body, finished | The stored response |
| Same key, still running | 409 |
| Same key, different body | 422 |

1. The client creates the key once per intent (a UUID) and reuses it on every retry.
2. Claim it with one insert under a unique constraint on (user, key). A read followed by a write is a race.
3. Store the body's hash and the result with it.
4. Keep keys at least 24 hours, and longer than the longest path that can resend.
5. Before calling an outside service, record what you are about to do, so an unknown result can be checked later.

   Wrong: `if not exists(key): charge(); save(key)`
   Correct: insert the key first; only the winner charges

## Rate limits

1. Limit sign-in, password reset, expensive work, and public endpoints.
2. Key by account or user; by IP address only as a second limit, because a whole office can share one.
3. Answer 429 with `Retry-After`.
4. A counter in memory works for one process only. With more, share it.

## Caching

1. Measure first, and fix the query before caching it.
2. Private responses: `Cache-Control: no-store`. Files with a hash in the name: long and immutable.
3. A cache key includes the user or tenant and every input. Every entry expires. Writes invalidate.
4. Do not cache permission decisions beyond one request.

## Long work

1. Anything over a few seconds leaves the request: answer 202 with a status URL.
2. Record the job in the database first. A job must be safe to run twice.
3. Add a queue service only when a database table is not enough.

Add a circuit breaker only after a slow dependency has actually taken other features down.
