# Schema, types, and tests

Commands were checked against CLI 3.5.0, which targets the local stack unless you pass `--remote`. Run `supabase <command> --help` on other versions.

## Choose

| Situation | Do |
|---|---|
| New project, or `supabase/schemas/` exists | Declarative: edit the files, generate the migration |
| Existing project with hand-written migrations | `supabase migration new <name>` |
| Data (rows, buckets) | Seed file or hand-written migration: schema files do not capture it |

Use one migration owner. Never run another migration tool on the same schema.

## Declarative change

1. Edit the files in `supabase/schemas/`.
2. `supabase db schema declarative sync -f <name> --no-apply`
3. Read the generated migration, including grants and policies.
4. `supabase db reset` to apply all migrations to a clean local database.
5. Run the tests and `supabase db advisors`.

Do not use `supabase db diff` in a declarative project.

## Types

```bash
supabase gen types --lang typescript > database.types.ts
```

Pass them to the client (`createClient<Database>`). Regenerate after each schema change, and let CI fail on a stale file.

## Tests

1. Create with `supabase test new <table>_rls`, run with `supabase test db`.
2. Wrap each file in `begin;` and `rollback;`.
3. Test the owner, another user, and `anon`. Include what must be refused.
4. A refused write raises `42501`: assert it with `throws_ok`. A refused read returns no rows.
5. Copy how to set the test user from the current testing docs: the forms differ between pages.

   Wrong: only "the owner can read the note"
   Correct: also "another user reads no rows" and "`anon` cannot insert"

## Verify

`supabase db reset` followed by `supabase test db` passes on a clean database.
