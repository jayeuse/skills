# Security, governance, and tenancy

## Access

1. Use separate roles: application (data only), migration (schema), read-only (investigation).
2. The application role is not superuser, owner, or `BYPASSRLS`.
3. Grant per table and operation. Review grants when adding a table: default privileges apply only to objects created after they are set, by the role they are set for.
4. Do not expose the database to the public internet.
5. Keep credentials in the environment or a secret manager. Rotate a leaked one at once.
6. Parameterize all queries.

## Tenant isolation

| Model | Use when | Cost |
|---|---|---|
| Shared tables with `tenant_id` | Default | One missing filter leaks data |
| Schema per tenant | Few tenants that need separate objects | Every migration runs per schema |
| Database per tenant | Contract or law requires separation, or per-tenant restore | Most to operate |

For shared tables:

1. `tenant_id` is `NOT NULL`, set by the server, never taken from the request.
2. Include it in unique constraints and leading index columns.
3. Make cross-tenant references impossible with a composite foreign key (below). Foreign key checks bypass row security.
4. Filter in one shared place in the application, and add row security where the engine has it.
5. Caches, search indexes, files, exports, and background jobs need the same tenant scope.
6. Test that tenant A cannot read, change, or reference tenant B's rows.

The parent needs a unique constraint on both columns:

```sql
ALTER TABLE project ADD CONSTRAINT uq_project_tenant_id_id UNIQUE (tenant_id, id);
ALTER TABLE task ADD CONSTRAINT fk_task_project
  FOREIGN KEY (tenant_id, project_id) REFERENCES project (tenant_id, id)
  ON DELETE SET NULL (project_id);  -- Postgres 15+; only if project_id is nullable
```

   Wrong: plain `ON DELETE SET NULL` (also nulls `tenant_id`, so the delete fails)
   Correct: name the column as above, or use `RESTRICT` and clear it in code

## Row security with a pooled connection (Postgres)

```sql
ALTER TABLE note ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON note TO app_role
  USING (tenant_id = (SELECT NULLIF(current_setting('app.tenant_id', true), '')::uuid));

-- every request
BEGIN;
SELECT set_config('app.tenant_id', $1, true);  -- true: this transaction only
-- queries
COMMIT;
```

   Wrong: `SET app.tenant_id = '...'` on a pooled connection (the next request inherits it)
   Correct: set it inside the transaction, as above

1. `(SELECT ...)` evaluates the setting once per query, not once per row.
2. Row security does not apply to the table owner. Connect the application as a separate role. If it must connect as the owner, add `FORCE ROW LEVEL SECURITY` and name that role in the policy.
3. A job that covers all tenants loops over them and sets the context for each. It does not use a role that bypasses row security.

Engine rules are in `postgres.md` and `supabase.md`. Without row security (MySQL, SQLite), enforce scope in the data access layer and test it.

## Audit logging

```sql
CREATE TABLE audit_log (
  id         uuid PRIMARY KEY DEFAULT uuidv7(),  -- Postgres 18+
  at         timestamptz NOT NULL DEFAULT now(),
  actor_id   uuid,                               -- NULL for system jobs
  action     text NOT NULL,
  entity     text NOT NULL,
  entity_id  uuid NOT NULL,                      -- match the project's key type
  changes    jsonb,                              -- changed fields: old and new
  request_id text
);
GRANT SELECT, INSERT ON audit_log TO app_role;   -- no UPDATE or DELETE
```

1. Agree which events matter: data changes, permission changes, logins, exports.
2. Write the entry in the same transaction as the change.
3. Application code knows the actor and intent. Triggers also catch manual SQL. Pick one per table, and say what it misses.
4. Make it append-only for the application role.
5. Never record passwords, tokens, or full sensitive records. Allow-list the fields.
6. Failed or rolled-back attempts leave no entry. Log them outside the transaction if they matter.
7. Index by entity and time, and define retention.
8. Use database audit extensions (such as pgAudit) when statements by administrators must be recorded.
9. Auditing in ORM hooks misses bulk updates, raw SQL, database cascades, and migrations. Block those paths or record them explicitly, and test it.

### Tamper evidence

Add only when someone must prove that entries were not changed.

1. Chain a hash over entries (or over sealed batches) and verify it on a schedule.
2. Keep the latest hash outside the database. Whoever can rewrite rows can also recompute a chain stored beside them.
3. After sealing starts, no migration or data fix may change or delete sealed rows.

## Encryption

1. In transit: require TLS and verify the server certificate (Postgres `sslmode=verify-full`).
2. At rest: encrypt disks and backups. This does not protect against someone who can run SQL.
3. Column encryption: only for specific secrets, with a maintained library and keys outside the database. Encrypted columns cannot be searched or sorted normally.
4. Hash passwords with a password hashing function. Never store them encrypted or plain.

## Governance

1. Know which columns hold personal or sensitive data.
2. Define retention and deletion for each, including backups, replicas, logs, and exports.
3. Data residency is a legal requirement. Ask the owner before choosing or adding a region, replica, backup target, or external service that receives data.
4. Do not copy production personal data into development, logs, or prompts. Use masked or synthetic data.
