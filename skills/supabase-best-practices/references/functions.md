# Database functions and Edge Functions

## Database functions

```sql
create function public.rename_note(note_id bigint, new_title text)
returns void
language plpgsql
security invoker
set search_path = ''
as $$
begin
  update public.notes set title = new_title where id = note_id;
  if not found then
    raise exception 'note not found';
  end if;
end;
$$;

revoke execute on function public.rename_note from public, anon;
grant execute on function public.rename_note to authenticated;
```

1. Keep `security invoker`, so RLS applies to the caller.
2. Use `security definer` only with `set search_path = ''`, full schema names, an `auth.uid()` check in the body, and preferably a schema that is not exposed. Never add it to silence a permission error.
3. A function is one transaction: use it for writes that must all succeed or all fail.
4. Postgres lets everyone execute a new function. Revoke, then grant.
5. Give each exposed function a unique name. Overloads are not supported.

   Wrong: two `insert` calls from the client for an order and its lines
   Correct: one `rpc()` call to a function that inserts both

## Edge Functions

1. Prefer a few larger functions over many small ones. Shared code goes in `functions/_shared/`.
2. Use `@supabase/server` for credentials. Do not check keys or tokens by hand.

```ts
import { withSupabase } from 'npm:@supabase/server@1'

export default {
  fetch: withSupabase({ auth: 'user' }, async (_req, ctx) => {
    const { data, error } = await ctx.supabase.from('notes').select()
    if (error) return Response.json({ message: 'could not read notes' }, { status: 500 })
    return Response.json(data)
  }),
}
```

3. `ctx.supabase` follows RLS. `ctx.supabaseAdmin` bypasses it: check permission yourself before you use it.
4. Pick the auth mode: `user` (signed-in), `secret` (cron, other functions), `publishable`, `none`.
5. For modes other than `user`, set `verify_jwt = false` under `[functions.<name>]` in `config.toml`.
6. A webhook with its own signature uses `none` and verifies the provider's signature inside the handler.
7. Store secrets with `supabase secrets set`. Make handlers short and safe to run twice.
8. For direct Postgres from a function, use the transaction pooler (see deploy.md).

   Wrong: `auth: 'none'` with no check, on a function that uses `supabaseAdmin`
   Correct: `auth: 'secret:<name>'`, or a verified provider signature

## Verify

`supabase functions serve`, then call each function with no credential and a wrong one. Both must be refused unless the function is public.
