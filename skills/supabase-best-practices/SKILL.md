---
name: supabase-best-practices
description: "Build and configure Supabase as the whole backend of an app: access control, auth, database and Edge Functions, storage, realtime, jobs, schema, tests, and releases. Use when starting, designing, changing, or reviewing an app whose backend is Supabase. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "supabase/agent-skills (MIT)"
    - "supabase/server (MIT)"
    - "official Supabase documentation and changelog, read 2026-12-10"
---

# Supabase Best Practices

Keep a Supabase backend safe and consistent: the database decides who sees what, and secrets stay on the server. The project's code and `AGENTS.md` win over this skill.

## STOP: read the references first

**This page alone is not enough for any task.** Before your first edit, command, or answer about the task:

1. Find **every** row below that matches. Usually several do.
2. Open each of those files now, in full. What you remember about Supabase does not count: it changes often.
3. Write `References read: <files>` before your first change.
4. If a file cannot be opened, stop and say so. Do not continue without it.

A neighbouring skill that is not installed, or does not match this stack, is not a blocker: say so and follow the project.

| If the task involves | Read |
|---|---|
| Choosing where logic goes, a new feature | `references/architecture.md` |
| Tables, RLS, grants, views, access rules | `references/data-access.md` |
| Sign-in, sessions, keys, tokens, Next.js server code | `references/auth.md` |
| `rpc()`, database functions, Edge Functions, webhooks | `references/functions.md` |
| Files, live updates, scheduled jobs, queues | `references/storage-realtime-jobs.md` |
| Schema changes, migrations, types, tests | `references/schema-and-testing.md` |
| Environments, CI/CD, connections, launch | `references/deploy.md` |
| A new project | `architecture.md`, `data-access.md`, `auth.md`, `schema-and-testing.md`, `deploy.md` |
| Product setup, current signatures, debugging | also load the official `supabase` skill, if installed (`npx skills add supabase/agent-skills --skill supabase`) |
| Code that imports `@supabase/server` | also load the official `supabase-server` skill, if installed (`npx skills add supabase/server --skill supabase-server`) |

   Wrong: add a table and a policy from memory
   Correct: `References read: data-access.md, schema-and-testing.md`, then write the schema and its tests

## When to use

**Use when:** Supabase is the backend: the app talks to it directly or through Edge Functions.

**Do not use when:** another server owns the business logic and Supabase only stores data (use a database skill).

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Supabase as the backend: where logic goes, access, auth, functions, storage, realtime, jobs, releases | Supabase as only a database behind another server (database skill) |
| The Supabase schema and policy workflow | Query tuning and general SQL design (database skill) |
| | Components, forms, and UI state (frontend framework skill) |

## Skill instructions

### Conventions

Apply these to new projects. In an existing project, follow its conventions and do not convert them unasked.

| Topic | Convention |
|---|---|
| Data path | Supabase client from the app, protected by grants and RLS |
| Multi-step writes | One database function, called with `rpc()` |
| Secrets and outside services | Edge Functions |
| Keys | `sb_publishable_` in the app, `sb_secret_` only on the server |
| Schema | Supabase CLI, declarative files in `supabase/schemas/` |
| Environments | Local, staging, production; CI deploys |

### Rules that always apply

1. **Check the changelog first** for breaking changes: `https://supabase.com/changelog.md`. Then read the docs page for the topic.
2. **Every exposed table has grants and RLS.** Grants decide which role reaches it. Policies decide which rows.
3. **Never trust the client.** Enforce each rule in a policy, constraint, database function, or Edge Function. A hidden button is not access control.
4. **Never put a secret key in a browser or a `NEXT_PUBLIC_` variable.** It bypasses RLS.
5. **Never authorize from `user_metadata`.** Users can edit it. Use `app_metadata` or a table.
6. **Ask before any command that targets a hosted project** (`--remote`, `db push`, `functions deploy`, `secrets set`).

   Wrong: filter `user_id` in the query and leave RLS off
   Correct: a policy that allows only the owner's rows, plus a test that another user gets none

### Procedure

1. Read the matching references (top of this page).
2. Write down who may do what, then the policy or function that enforces it.
3. Change the schema locally and add the refusal tests.
4. Run `supabase test db` and `supabase db advisors`.
5. Report what you ran, what it showed, and what you did not run.

## Checklist

- [ ] `References read:` names every matching file, and each was opened in this task.
- [ ] Each new exposed table has grants, RLS, policies, and a refusal test.
- [ ] No secret key can reach the client.
- [ ] Commands and results are reported, or the gap is named.
