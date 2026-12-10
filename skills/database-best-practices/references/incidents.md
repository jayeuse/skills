# Incidents

1. Look first, with reads only. Say what you see before changing anything.
2. Restarting, killing sessions, failing over, restoring, and deleting files each need approval.
3. Note times and commands as you go.

## Queries are stuck

Find the blocker, not the victims.

```sql
SELECT pid, pg_blocking_pids(pid) AS blocked_by, state, xact_start, left(query, 120)
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0 OR state = 'idle in transaction';
```

MySQL: `SHOW FULL PROCESSLIST`, `information_schema.innodb_trx`, `sys.schema_table_lock_waits`, and `sys.innodb_lock_waits`. Cancel the statement (`pg_cancel_backend`, `KILL QUERY`) before ending the session.

## Data was deleted or overwritten

1. Stop the process that is doing it.
2. Record the time just before the damage.
3. Restore into a **new** instance at that point, then copy the affected rows back after review.
4. Do not restore over production: later writes would be lost.

## Disk is filling

1. Find what grows: tables, indexes, change log, temporary files, unused replication slots, failed log archiving.
2. Never delete database or change log files by hand.

## Slow after a change

Compare query plans and statistics before and after. Roll back the change if users are affected, then investigate.

   Wrong: restart the database to clear a lock pile-up, then look
   Correct: capture the blocking query, then ask to cancel it
