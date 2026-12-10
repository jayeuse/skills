# Environments, releases, connections

## Environments

Local (`supabase start`), a separate staging project, and production. `develop` deploys to staging and `main` to production. Never reuse the production project as staging.

## Release

1. CI starts a local stack, resets the database, and runs the tests.
2. `supabase db push --dry-run --remote` shows what will apply.
3. After approval, CI runs `supabase db push --remote` and `supabase functions deploy`.
4. `supabase db advisors --remote` after the release.

CI needs `SUPABASE_ACCESS_TOKEN` (a scoped token), `SUPABASE_DB_PASSWORD`, and `SUPABASE_PROJECT_ID`. Pin the CLI version: version 3 changed the default target.

   Wrong: change the production schema in the dashboard
   Correct: change it locally, commit the migration, let CI apply it

## Connections

The app uses the API, not a Postgres connection. These apply to tools and to functions that connect directly.

| Mode | Port | Use |
|---|---|---|
| Direct | 5432 | Migrations, `pg_dump`; needs IPv6 or the IPv4 add-on |
| Session pooler | 5432 | Long-lived process on IPv4 |
| Transaction pooler | 6543 | Serverless and Edge Functions; turn prepared statements off |

## Before launch

- Own SMTP provider, CAPTCHA, and rate limits set.
- RLS on every exposed table, advisors clean.
- Backups you can restore. A free project cannot download backups and can pause after a quiet week.
- Point-in-time recovery if the database is over 4 GB.
- No secret key in the built client files.

## Verify

Search the production build for `sb_secret_`: it must find nothing. Restore a backup into a spare project once.
