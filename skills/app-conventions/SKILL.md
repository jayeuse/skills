---
name: app-conventions
description: "One way to handle the concerns every web app shares, in any stack: error format, status codes, pagination, filtering, sorting, serialization, validation, transactions, timeouts, retries, idempotency, rate limits, caching, background work, logging, audit log, config, feature flags, CORS, security headers, secrets, and languages, with a FastAPI and Next.js starter for list filters and audit log. Use when designing or changing an API, a list, an outbound call, logging, or settings, or when starting a project. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "RFC 9457; IETF Idempotency-Key and RateLimit drafts; Google AIP-132, 158, 160"
    - "OWASP Logging and REST Security cheat sheets; AWS Builders' Library on retries"
    - "addyosmani/agent-skills api-and-interface-design (MIT); affaan-m/ecc api-design, error-handling (MIT)"
    - "samber/developer-platform-skills public-api-design-review (MIT)"
    - "wshobson python-resilience, secondsky idempotency-handling (MIT); getsentry security logging (Apache-2.0)"
    - "Martin Fowler, Feature Toggles"
---

# App Conventions

Decide each shared concern once, so every project behaves the same. This skill says **what** an app does; a framework skill says how to code it. The project's code and `AGENTS.md` win over this skill.

## STOP: read the references first

**This page alone is not enough for any task.** Before your first edit, command, or answer about the task:

1. Find **every** row below that matches.
2. Open each of those files now, in full. What you remember about the topic does not count.
3. Write `References read: <files>` before your first change.
4. If a file or skill cannot be opened, stop and say so.

A neighbouring skill that is not installed, or does not match this stack, is not a blocker: say so and follow the project.

| If the task involves | Read |
|---|---|
| Endpoints, request or response shapes, errors, status codes, API changes | `references/api-contract.md` |
| Lists, pagination, filtering, sorting, search | `references/lists.md` |
| Outbound calls, retries, duplicate requests, limits, caching, long work | `references/reliability.md` |
| Logs, request IDs, "who changed this" | `references/logging-and-audit.md` |
| Request flow, validation, transactions, settings, feature flags | `references/request-lifecycle.md` |
| CORS, security headers, secrets, encryption | `references/security-baseline.md` |
| A second language, locales, translated text | `references/i18n.md` |
| Adding filters, sorting, or an audit log to a FastAPI or Next.js project | also `assets/README.md` |
| Sign-in, sessions, roles | also load a sign-in skill, if installed |

   Wrong: invent a new error shape for one endpoint
   Correct: `References read: api-contract.md`, then use the shared shape

## When to use

**Use when:** starting a project, designing an API, or adding any concern in the table above.

**Do not use when:** only changing visual design; writing framework code with no new behavior (use the framework's skill).

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Contracts and behavior that cross layers | Other code for them (framework and language skills) |
| What to log and audit | Sign-in and permissions (auth skill) |
| When to retry, cache, or limit | Schema, indexes, locks (database skill) |
| CORS and header policy | Proxy, HTTPS, secret storage on servers (deployment skill) |

## Skill instructions

### Conventions

Apply these to new projects. In an existing project, follow its contract and do not convert it unasked.

| Concern | The way |
|---|---|
| Errors | One body, `application/problem+json` (RFC 9457), with `request_id` |
| Fields | `snake_case`; times RFC 3339 in UTC; IDs as strings (UUIDv7) |
| Lists | `limit` and `offset`, default 20, maximum 100; `{"total", "items"}` |
| Sort and filter | `?sort=-created_at`; one query parameter per field; allowlisted |
| Transactions | One per use case; no outbound calls inside |
| Outbound calls | Always a timeout; retry only safe calls, 3 attempts, backoff with jitter |
| Duplicates | Database constraint first; `Idempotency-Key` for risky `POST`s |
| Limits | 429 with `Retry-After` on sign-in and costly endpoints |
| Caching | None until measured; private responses `no-store` |
| Logs | Structured, to standard output, one request ID per request |
| Audit | Append-only table, written in the same transaction as the change |
| Settings | Environment variables, validated at startup, no fallback secrets |
| Flags | One environment variable, default off, with a removal date |
| CORS | None: serve web and API from one origin |

   Wrong: `{"success": false, "msg": "Nope"}` with status 200
   Correct: status 409 and `{"type": "/errors/conflict", "title": "Conflict", "status": 409, "detail": "That name is taken.", "instance": "/api/v1/projects", "request_id": "..."}`

### Rules that always apply

1. **Be consistent before being clever.** The same thing has the same name and shape everywhere.
2. **Validate at the edge** (requests, other services, files, environment), and trust types inside.
3. **Add, do not change.** Clients depend on anything they can observe.
4. **No silent failure.** Handle an error, or let it reach the one place that logs it.
5. **Do not build for scale you do not have.** No queue, cache, flag service, or circuit breaker without a measured need.

   Wrong: add a cache layer to a new project "for performance"
   Correct: ship without it; measure; fix the query first

### Procedure

1. Read the matching references (top of this page).
2. Look at how the project already does it, and follow that. If it has no way yet and `assets/` matches the stack, copy that pattern.
3. Write down any new decision where the next person will find it.
4. Test the behavior from outside: the status, the body, the second request, the failure.

## Checklist

- [ ] `References read:` names every matching file, and each was opened in this task.
- [ ] Errors use the shared body and a correct status code.
- [ ] Every list is bounded and has a stable order.
- [ ] Every outbound call has a timeout, and retries are safe to repeat.
- [ ] No secret or personal data is logged.
- [ ] Changes that someone will ask about are audited.
- [ ] Nothing existing was renamed or removed without a transition.
