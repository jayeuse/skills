# Transactions and concurrency

1. Group changes that must succeed together in one transaction. Keep it short, with no network calls or user waits inside.
2. Know the default isolation: Postgres `READ COMMITTED`, MySQL `REPEATABLE READ`; SQLite allows one writer.
3. Prevent lost updates with, in order of preference: an atomic `UPDATE`, a constraint, a version column, `SELECT ... FOR UPDATE`.
4. Retry serialization failures (possible under `REPEATABLE READ` and `SERIALIZABLE`) and deadlocks: rerun the whole transaction including its reads, a limited number of times, with backoff. Send no external effects before commit.
5. Lock rows in a consistent order. When two transactions can each pass a check and together break a rule (write skew), use `SERIALIZABLE` or lock a shared row.
6. Give retried requests an idempotency key with a unique constraint.
7. For a job queue in the database, claim rows with `FOR UPDATE SKIP LOCKED`.
8. For stock, balances, and quotas, record each movement as a row and update the current total in the same transaction. Add a `CHECK` where the total cannot be negative.
9. To serialize work that has no single row to lock (a first insert, a nightly job, a numbered sequence), use an advisory lock. In Postgres prefer `pg_advisory_xact_lock`, which ends with the transaction; session locks break under transaction pooling. Derive keys in one place so unrelated features do not collide.
10. Test concurrency on the production engine. SQLite has no row locks, so `FOR UPDATE` logic is not exercised there.

   Wrong: read `stock`, subtract in code, write it back
   Correct: `UPDATE item SET stock = stock - 1 WHERE id = :id AND stock > 0`, then check the row count
