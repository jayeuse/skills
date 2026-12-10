# Migrations

## Before applying

1. Check the tool's status: pending migrations and drift.
2. Read the SQL (use the tool's preview). Look for drops, rewrites, full-table scans, and non-concurrent index builds.
3. Ask: do the old and the new application version both work with this schema?
4. Test on a copy with realistic size. An empty database hides lock and data problems.
5. Check existing data against a new constraint first (nulls, duplicates, orphans).

## Expand, migrate, contract

For renames, type changes, splits, and required columns:

1. **Expand:** add the new column or table. It is nullable or has a safe default.
2. Deploy code that writes both shapes.
3. **Migrate:** backfill old rows in batches, then compare old and new.
4. Deploy code that reads the new shape, then code that stops writing the old one.
5. **Contract:** drop the old shape in a later release, with a backup.

## Backfills

1. Batch by primary key range and commit each batch.
2. Make it resumable and safe to run twice.
3. Watch lock waits and replica lag. Stop if they rise.

   Wrong: `UPDATE orders SET status = 'new';` inside the schema migration
   Correct: a separate batched job: `... WHERE id > :last AND id <= :next AND status IS NULL`

## Failure and rollback

1. Know whether DDL is transactional: it is in Postgres and SQLite (with exceptions such as concurrent index builds), not in MySQL.
2. After a partial failure, inspect the real schema and the tool's history before running anything again.
3. A down migration restores structure, not dropped data. For destructive steps, plan a restore or a forward fix.

## Data fixes

1. Write a script, not typed statements. It is a dry run by default, prints the count and a sample, and needs an explicit flag to execute.
2. Make it safe to run twice. Postgres and SQLite can rehearse it inside a transaction you roll back. MySQL cannot do that for DDL.
3. Keep the old values until the result is verified, with the same protection as the source.

## Software installed at customers

You cannot inspect or repair these databases by hand.

1. Migrations run unattended, and every supported release can upgrade to the new one. Do not squash released migrations without requiring an intermediate upgrade.
2. Check free disk space, then back up and verify before upgrading.
3. If the upgrade fails, restore the data and the previous application version together.
4. Expect duplicates, nulls, and tables far larger than yours. Handle them, or stop with a clear message.
5. Test upgrades from the oldest supported release, with data.
6. Log the schema version and each step, so a support report shows where it stopped.

   Wrong: `ADD CONSTRAINT ... UNIQUE` and assume customers have no duplicates
   Correct: detect them first, then resolve by an agreed rule or stop before any change

## In CI and deploys

1. Apply all migrations to an empty database.
2. Check that models and migrations agree, if the tool can.
3. Lint migration SQL if the project has a linter.
4. Run migrations once per deploy, as a separate step with its own database role, not from every app instance at startup.
5. When two branches add migrations, combine them with the tool before deploying. Never rewrite an applied one.
