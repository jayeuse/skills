# SQLite

## Connection setup

Set on **every** connection (`journal_mode` persists in the file):

```sql
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;   -- off by default
PRAGMA busy_timeout = 5000;
PRAGMA synchronous = NORMAL;
```

1. One writer at a time. Keep write transactions short and start them with `BEGIN IMMEDIATE`.
2. Use `STRICT` tables (3.37+). Otherwise a column accepts any type.
3. Generate UUIDv7 in the application and store it one way (`BLOB` of 16 bytes, or `TEXT`). Store dates one way: ISO-8601 text or epoch integers. Store money as integer minor units.
4. Do not put the database on a network filesystem.
5. Back up with `.backup` or `VACUUM INTO`. Never copy a live file or delete its `-wal` file.

6. Long read transactions and unclosed cursors stop checkpoints, so the `-wal` file keeps growing.
7. Run `PRAGMA optimize` periodically, and `PRAGMA integrity_check` on a restored copy.
8. For `database is locked`, check in order: `busy_timeout` on that connection, WAL mode, a deferred transaction upgrading to a write, a long writer, many writing processes.
9. If many servers must write, or the database must enforce per-user access, use Postgres or MySQL.

## Schema changes

`ALTER TABLE` can add, rename, and drop columns, with restrictions: a new `NOT NULL` column needs a constant default, and a column used by a key, index, or constraint cannot be dropped. Other changes (type, constraint, key) rebuild the table.

**Turn foreign keys off for a rebuild.** With them on, `DROP TABLE` deletes the rows first, and `ON DELETE CASCADE` silently removes child rows.

```sql
PRAGMA foreign_keys = OFF;   -- outside the transaction
BEGIN IMMEDIATE;
-- create new_table, copy rows, drop old, rename new
-- recreate indexes, triggers, views
PRAGMA foreign_key_check;    -- must return no rows
COMMIT;
PRAGMA foreign_keys = ON;
```

Migration tools often generate this rebuild (for example Alembic batch mode). Check that the migration connection has foreign keys off, even if the application turns them on.

   Wrong: `cp app.db backup.db` while the app writes
   Correct: `VACUUM INTO 'backup.db';`
