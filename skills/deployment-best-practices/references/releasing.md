# Releasing and rollback

## Match the care to the risk

| Risk | Examples | Do |
|---|---|---|
| Low | Text, styling, docs | Normal release |
| Standard | New feature, added table or column | The full order below |
| High | Auth, payments, data migration, anything not reversible | Also rehearse on a copy, name who approves, and release in a quiet window with that person available |

The riskiest part sets the level.

## State before you start

1. What changes, and the full commit SHA.
2. New settings or secrets.
3. Migrations: how long on real data size, and what they lock.
4. The way back, and what it cannot undo.
5. Who is told, and when.

## Order

1. CI is green on the exact commit, and its images exist (Compose).
2. Set new variables on the server (Compose: `.env`; native: `/etc/app/api.env`).
3. Check disk space.
4. Back up the database.
5. Run migrations once, with the new code.
6. Start the new release and wait for healthy.
7. Verify: `/health`, sign in, one main flow that reads **and** writes, logs.
8. Watch for 15 minutes.

Each setup's `deploy.sh` does steps 4 to 6 and appends to `releases.log`. It checks only that services answer, so step 7 is still yours. A restart can take a few seconds. Say this; do not claim zero downtime.

## Migrations at release time

1. Never run migrations when a container starts, or as a startup dependency. After a rollback, the old code does not know the newest revision and fails to start.

   Wrong: `CMD alembic upgrade head && fastapi run app/main.py`
   Correct: one release step (`docker compose run --rm migrate`, or the migration line in the native `deploy.sh`)

2. Migrations run **while the old release still serves users**, and it keeps the new schema after a rollback. So the old code must work with the new schema. Add first, remove in a later release (expand and contract). Never rename or drop something the running code uses.
3. Do not use a down migration as the rollback. It can destroy data written since the release. Fix forward, or restore if data is damaged (`backups.md`).
4. A long backfill is its own job after the release, not part of the migration.

## Compatibility between web and API

Open browser tabs keep running the old frontend. Keep removed fields and routes working for at least one release.

   Wrong: rename `title` to `name` in the API and web app in one release
   Correct: return both, move the web app, remove `title` in the next release

## Rollback

| Seen | Action |
|---|---|
| Service unhealthy, main flow broken, security hole | Roll back now |
| Clearly more errors, or much slower than before | Roll back, then investigate |
| Wrong or damaged data | Stop writes first, then decide: fix forward or restore |
| Cosmetic defect | Fix forward in a normal release |

1. Rollback is the previous release (image tag and its commit's config, or release folder), not a rebuild and not a hotfix on the server.
2. Keep the previous images or folders. Offline sites cannot pull them again.
3. After a rollback, verify again and record what happened.

## Urgent fixes

A hotfix is a small normal release: a test that fails first, the fix, CI, the deploy script. Never edit files in a running container or on the server; the next release erases the edit.

## Risky features

Put them behind one environment variable that turns them off without a new build. Give it a removal date. Do not add a flag service for this.
