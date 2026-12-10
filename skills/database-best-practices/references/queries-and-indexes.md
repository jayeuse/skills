# Queries and indexes

## Finding the problem

1. Measure first: find the slow or frequent query in logs or statistics.
2. Read the plan on data of realistic size. `EXPLAIN ANALYZE` runs the statement, so wrap a write in a transaction that you roll back, and avoid heavy runs on a busy primary.
3. Change one thing and compare plans and timings.

## Indexes

1. In a composite index, put equality columns first, then the range or sort column.
2. A function or type conversion on a column prevents use of its plain index. Rewrite the condition or index the expression.
3. Every index slows writes. Do not add duplicates of an existing prefix.
4. Check usage statistics over a full business cycle before dropping an index, including replicas.

   Wrong: `WHERE date(created_at) = '2026-01-01'`
   Correct: `WHERE created_at >= '2026-01-01' AND created_at < '2026-01-02'`

## Query shape

1. Select the columns you need.
   `NOT IN (subquery)` returns nothing if the subquery yields a `NULL`. Use `NOT EXISTS`.
2. Load related rows in one query or one batch, not one query per row (N+1).
3. Use the engine's upsert instead of read-then-write.
4. Insert in batches inside a transaction.
5. An exact total over a large filtered set is expensive. Cap it ("10,000+"), estimate it, or drop it.
6. For keyset pagination, filter on all sort columns:

```sql
SELECT id, created_at FROM note
WHERE (created_at, id) < (:last_created_at, :last_id)
ORDER BY created_at DESC, id DESC
LIMIT 20;
```
