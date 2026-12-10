# Architecture

Where each piece of logic goes when Supabase is the backend.

## Choose

| Situation | Do | Costs |
|---|---|---|
| Read or write rows the user may access | Supabase client plus RLS | All rules live in SQL |
| Several writes that must succeed together | Database function (`rpc()`) | Logic in PL/pgSQL |
| Data-heavy calculation | Database function | Database load |
| Rule about one row or uniqueness | Constraint | Less friendly error text |
| Secret key, outside API, webhook, email, payment | Edge Function | Deno runtime, cold starts |
| Low-latency endpoint with its own logic | Edge Function | One more deploy unit |
| Next.js Server Component or Action | `@supabase/ssr` client with the user's session | RLS still applies |
| Work on a schedule | Cron | Job limits (see storage-realtime-jobs.md) |
| Work that can wait or retry | Queues | You write the consumer |

## Rules

1. Start with the client and RLS. Move to a function only for a reason in the table.
2. Keep core rules in Postgres (constraints, policies, database functions). They hold for every caller.
3. Do not build a second API layer that only forwards queries.
4. If a rule does not fit RLS, such as "no overlapping bookings", use a constraint or a database function.

   Wrong: the client checks for a clash, then inserts
   Correct: the database rejects the clash with a constraint

## Layout of a new project

```text
supabase/
  config.toml
  schemas/        desired schema, the source of truth
  migrations/     generated, committed
  functions/
    _shared/      code used by more than one function
    <name>/       one folder per function, hyphenated names
    tests/
  tests/          pgTAP files
  seed.sql        data, which schema files do not capture
```

## Verify

For each feature, name where each rule is enforced and which test proves a refusal.
