# Data access: grants, RLS, views

For every table or view the app can reach.

## Table setup

Since 2026-10-30, new `public` tables are not exposed to the Data API by default. Write the grants in the migration. Revoke first, so the result is the same on every project.

```sql
alter table public.notes enable row level security;

revoke all on table public.notes from anon, authenticated;
grant select, insert, update, delete on table public.notes to authenticated;
grant select, insert, update, delete on table public.notes to service_role;

create policy "owner reads" on public.notes
  for select to authenticated using ((select auth.uid()) = user_id);
create policy "owner inserts" on public.notes
  for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "owner updates" on public.notes
  for update to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
create policy "owner deletes" on public.notes
  for delete to authenticated using ((select auth.uid()) = user_id);

create index on public.notes (user_id);
```

## Rules

1. Write one policy per operation, and name the role with `to`.
2. `to authenticated` alone is not authorization. Add the ownership or membership condition.
3. Give `update` both `using` and `with check`, or a user can hand a row to someone else. An update also needs a select policy.
4. Wrap auth calls as `(select auth.uid())`, and index every column a policy filters on.
5. Never add `or auth.uid() is null`.
6. Do not use `auth.role()`. Anonymous sign-ins also have the `authenticated` role.
7. Create views with `security_invoker = true`. Views bypass RLS by default.
8. Put tables that the app must not reach in a schema that is not exposed.

   Wrong: `using (auth.role() = 'authenticated')`
   Correct: `to authenticated using ((select auth.uid()) = user_id)`

## Verify

Run `supabase test db` with a case for the owner, another user, and `anon`. Then `supabase db advisors`. A query as `postgres` proves nothing about RLS.

## Symptoms

| Symptom | Check |
|---|---|
| Error `42501` | A grant is missing, or a `with check` failed |
| Empty result, no error | The policy matches no rows |
| Update changes 0 rows | The select policy is missing |
