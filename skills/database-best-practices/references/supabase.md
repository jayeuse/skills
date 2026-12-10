# Supabase

Read `postgres.md` too. These rules are for Supabase as a database. If Supabase is the whole backend, use a Supabase backend skill, if installed. Supabase changes often: check `https://supabase.com/changelog.md`, current docs, and `supabase <command> --help`.

## Security

1. Enable RLS on every table in an exposed schema (`public` by default). Grants and RLS are separate.
2. Since 2026-10-30, new `public` tables are not exposed to the Data API by default. Write `GRANT` lines in the migration when the Data API needs the table. If nothing uses the Data API, turn it off.
3. Policies name the role and the owner rule: `TO authenticated USING ((select auth.uid()) = user_id)`. `TO authenticated` alone lets any signed-in user see all rows.
4. Never authorize from `user_metadata`; users can edit it. Use `app_metadata`.
5. Use `sb_publishable_` and `sb_secret_` keys; `anon` and `service_role` keys are deprecated in early 2027. A secret key stays on the server and bypasses RLS.
6. A server that connects as the table owner, or as a role with `BYPASSRLS`, skips RLS. Check permissions in that server, or connect with a restricted role.
7. Create views with `security_invoker = true`.
8. Keep `SECURITY DEFINER` functions out of exposed schemas, set `search_path = ''`, check the caller inside, and revoke `EXECUTE` from `PUBLIC`. Never add one to silence a permission error.
9. Storage upsert needs `INSERT`, `SELECT`, and `UPDATE` policies.
10. Run the database advisors after schema changes.

   Wrong: `USING (auth.role() = 'authenticated')`
   Correct: `TO authenticated USING ((select auth.uid()) = user_id)`

## Schema workflow

1. One migration owner. If your backend's tool (Alembic, Prisma, Drizzle) owns the schema, do not also write Supabase CLI migrations for it.
2. If the Supabase CLI owns it and `supabase/schemas/` or `schema_paths` exists, edit the declarative files, then generate and read the migration.
3. Otherwise create files with `supabase migration new <name>`. Do not invent filenames.
4. Iterate on the local database; commit a clean migration.
5. CLI 3 targets the local stack unless you pass `--remote`. Anything with `--remote` needs approval.
6. Do not migrate Supabase-owned schemas such as `auth` and `storage`, or map their tables as your models, even when another tool owns your migrations.

## Connections

| Mode | Port | Use |
|---|---|---|
| Direct | 5432 | Migrations and long-lived servers; needs IPv6 or the IPv4 add-on |
| Session pooler | 5432 | Long-lived servers on IPv4 |
| Transaction pooler | 6543 | Serverless; turn prepared statements off in the driver |
