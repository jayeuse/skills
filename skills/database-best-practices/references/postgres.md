# PostgreSQL

## Types and schema

1. Use `timestamptz`, `numeric` for money, `text` (add a `CHECK` for a length limit), and `jsonb`.
2. Primary keys are `uuid` holding UUIDv7: `DEFAULT uuidv7()` from version 18, otherwise generate it in the application.
3. Foreign key columns are **not** indexed automatically.
4. `UNIQUE` allows several `NULL`s. Use `NULLS NOT DISTINCT` (15+) to allow one.

## Changes on a live table

Set `SET lock_timeout = '5s';` and retry on failure. Without it, a waiting `ALTER TABLE` blocks every later query on the table.

Migration tools usually wrap a file in a transaction. For `CONCURRENTLY`, turn that off: Alembic `op.get_context().autocommit_block()`, Django `atomic = False`, Rails `disable_ddl_transaction!`. `ADD CONSTRAINT` has no `IF NOT EXISTS`.

| Change | Safe way |
|---|---|
| Add column | Nullable, or a non-volatile default (a constant, or `now()`): no rewrite. A volatile default (`gen_random_uuid()`, `clock_timestamp()`) rewrites the table |
| Index | `CREATE INDEX CONCURRENTLY`, outside a transaction. A failed build leaves an invalid index: drop it and rebuild. Never add `IF NOT EXISTS`, which skips over the invalid one |
| Foreign key or check | `ADD CONSTRAINT ... NOT VALID`, then `VALIDATE CONSTRAINT` in a separate transaction |
| Unique or primary key | Build a unique index concurrently, then `ADD CONSTRAINT ... USING INDEX` |
| `NOT NULL` | Add `CHECK (col IS NOT NULL) NOT VALID`, validate, `SET NOT NULL`, drop the check |
| Change type, rename | Expand and contract. Most type changes rewrite the table |

## Row-level security

1. `ENABLE ROW LEVEL SECURITY` with no policy denies all rows to normal roles.
2. The table owner, superusers, and `BYPASSRLS` roles skip it. Run the application as a separate role and test as that role. `FORCE ROW LEVEL SECURITY` is for the case where the owner must obey it too.
3. An `UPDATE` also needs a matching `SELECT` policy.
4. `WITH CHECK` defaults to the `USING` expression. Write it out when new rows have a different rule.
5. Views run with their owner's rights. Use `security_invoker = true` (15+).
6. Index the columns that policies filter on, and wrap function calls in `(SELECT ...)` so they run once per query.
7. Permissive policies combine with `OR`, so a second one widens access. Add a rule that must always hold, such as tenant isolation, `AS RESTRICTIVE` alongside the permissive grants.
8. Give every `SECURITY DEFINER` function a fixed `search_path` with trusted schemas and `pg_temp` last.

## Tables that update constantly

For counters, presence, queues, and status rows:

1. An update that changes no indexed column can skip index writes (HOT) if the page has room. Avoid indexing columns that change on every update.
2. Lower `fillfactor` (for example 90) to leave that room. It applies to pages written afterwards.
3. Set per-table autovacuum thresholds when dead rows build up.
4. Measure first: `n_tup_upd`, `n_tup_hot_upd`, and `n_dead_tup` in `pg_stat_user_tables`.

## Vacuum and long transactions

1. Never disable autovacuum. It also prevents transaction ID wraparound, which stops all writes.
2. A long or idle-in-transaction session stops cleanup across the database. Set `idle_in_transaction_session_timeout`.
3. If dead rows keep growing, look for long transactions, unused replication slots, and forgotten prepared transactions.
4. `VACUUM FULL` locks the table against reads and writes. Use `pg_repack` for a live table.

## Diagnostics

`EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements`, `pg_stat_activity` (long and idle-in-transaction sessions), and autovacuum activity on high-churn tables.
