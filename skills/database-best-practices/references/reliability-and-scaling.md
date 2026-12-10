# Reliability, availability, and scaling

## Backups and point-in-time recovery

1. Ask the owner how much data loss and downtime are acceptable. Design from the answer.
2. Automate backups. Point-in-time recovery needs a base backup plus the change log (WAL or binlog).
3. A backup is unproven until restored. Test restores on a schedule.
4. Restore into a new instance and verify before replacing anything.
5. Keep a copy outside the database host and account.
6. A replica is not a backup: it repeats a bad `DELETE`.
7. Back up uploaded files and the database as one set, and restore them together, or rows will point at missing files.
8. Check what a restore needs beyond the data: roles (`pg_dump` omits them), extensions, settings, and application secrets.
9. Encrypt backups and keep the key somewhere else. The restore test uses that stored key.
10. A logical dump (`pg_dump`, `mysqldump`) cannot recover to a point in time. Do not rely on it alone in production.
11. Alert when change log archiving fails. In Postgres the log then piles up until the disk is full.

## Branching

1. Use a database branch to test a migration against realistic data.
2. A branch with copied data holds the same sensitive data: apply the same access rules, or mask it.
3. Delete branches after use. Changes reach production through migration files, not by editing it from a branch.

## Connections and monitoring

1. Use a pool. Pool size times instance count stays below the server's limit.
2. Set statement, lock, and idle-in-transaction timeouts where supported.
3. Transaction-mode pooling breaks session `SET`, temporary tables, `LISTEN`, session-level advisory locks, and, depending on the pooler and its version, prepared statements. Run migrations on a direct connection.
4. Watch slow queries, lock waits, connections, disk, replication lag, and backup success.

## Replication and read replicas

1. Replicas lag. Read your own writes, and anything that guards a write, from the primary.
2. Asynchronous failover can lose recent commits. Say whether that is acceptable.
3. Test failover, including how the application reconnects.

## Partitioning

1. Try indexes, query fixes, and archiving first.
2. Choose a partition key that most queries filter on.
3. Primary and unique keys must include the partition key. MySQL partitioned tables cannot have foreign keys.
4. Automate creating future partitions and dropping old ones.

## Sharding

1. The last step, after query tuning, a larger server, replicas, and partitioning. Get owner approval.
2. Choose a shard key that keeps related rows together (often the tenant).
3. Expect no cheap cross-shard joins, transactions, or uniqueness.
4. Do not range-shard on a UUIDv7: all new rows land on one shard.

   Wrong: add shards because a query is slow
   Correct: read the plan and fix the query
