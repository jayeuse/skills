# Backups and recovery

## Agree on two numbers first

| Question | Example | Drives |
|---|---|---|
| How much data may be lost? | One day | Backup frequency. Minutes needs point-in-time recovery |
| How long may it be down? | Four hours | A spare server, a rehearsed restore, offline images |

Do not promise a number that no drill has met.

## What to back up

| Item | How |
|---|---|
| Database | `backup.sh` daily, and before each release |
| Uploaded files | Copy the volume or folder. A dump does not hold them |
| `.env` and secrets | Encrypted, in a password manager. A restore may not run without them |
| Caddy data | Needed at internal-certificate sites |
| Database roles (native) | `pg_dumpall --globals-only`; a database dump has none |
| Code and images | Git and the registry; offline sites keep the last bundles |

## Rules

1. At least one copy off the server, and one that the server's own credentials cannot delete.
2. Encrypt copies that leave the site.
3. Keep history (14 days or more): damage is often found late.
4. A backup job that fails must tell someone.
5. A backup that was never restored is unproven.

   Wrong: a nightly dump on the same disk, never opened
   Correct: a nightly dump, copied elsewhere, restore tested monthly

## Test a restore

`bash restore-test.sh backups/<file>.dump` restores into a scratch database, counts the tables, and removes it. Also check a few real rows, and note how long it took.

## Restore for real

Writes made after the dump are lost. Say how much, and get approval first.

1. Stop the writers: `docker compose stop api` (native: `systemctl stop app-api`).
2. Restore into a new database, and keep the damaged one:

```bash
docker compose exec -T db createdb -U app app_restored
docker compose exec -T db pg_restore -U app -d app_restored --exit-on-error < backups/<file>.dump
```

3. Check the data in `app_restored`.
4. Swap the names:

```bash
docker compose exec -T db psql -U app -d postgres -c 'ALTER DATABASE app RENAME TO app_damaged'
docker compose exec -T db psql -U app -d postgres -c 'ALTER DATABASE app_restored RENAME TO app'
```

Native: the same with `runuser -u postgres -- createdb -O app ...`.

5. Start the release that matches the dump's schema, then check `/health` and a main flow.
6. Delete `app_damaged` only after the owner confirms.

## Rebuilding a lost server

Prepare a server (`server-setup.md`), put back the config and `.env`, start `db`, restore, then deploy the recorded version. Write this for your own site and try it once.
