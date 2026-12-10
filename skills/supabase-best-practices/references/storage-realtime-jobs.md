# Storage, Realtime, Cron, Queues

## Storage

Every operation is refused until a policy on `storage.objects` allows it. Secret keys skip policies.

```sql
create policy "upload to own folder" on storage.objects
  for insert to authenticated
  with check (
    bucket_id = 'documents'
    and (storage.foldername(name))[1] = (select auth.jwt()->>'sub')
  );
create policy "read own files" on storage.objects
  for select to authenticated
  using (bucket_id = 'documents' and (select auth.jwt()->>'sub') = owner_id);
```

1. Keep buckets private. A public bucket serves any file to anyone who has the path.
2. Replacing a file (upsert) needs insert, select, and update policies.
3. Do not change Supabase's own tables or map them as your models. Add policies only.

## Realtime

1. Prefer Broadcast to Postgres Changes: it scales better and is safer.
2. Broadcast: a trigger calls `realtime.broadcast_changes(...)`, a policy on `realtime.messages` says who may listen, and the client joins with `config: { private: true }`.
3. Limit that policy to the topics the user may see, not `using (true)`, when topics hold private data.
4. A `security definer` trigger function also needs `set search_path = ''` and full schema names.
5. The `realtime` schema is locked: add policies on `realtime.messages`, create nothing else there.

## Cron

Cron runs SQL, a database function, or an HTTP call such as an Edge Function. Keep at most 8 jobs running at once, each under 10 minutes. Run history is in `cron.job_run_details`. Store a key that a job needs in Vault, never in the SQL.

## Queues

Queues use `pgmq` and keep messages in Postgres. Give consumers access with API permissions and RLS. Make the consumer safe to run twice. Read the current Queues quickstart for function names.

## Verify

Try each file and channel as a second user and as `anon`. For jobs, read the run history, not only the schedule.

   Wrong: a public bucket for user documents with hard-to-guess names
   Correct: a private bucket with an owner folder policy
