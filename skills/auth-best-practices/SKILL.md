---
name: auth-best-practices
description: "Sign-in and permissions for web apps in any stack: password storage and rules, server-side sessions and cookies, CSRF, throttling, password change and reset, account creation, roles and object-level authorization, SSO with Google or Microsoft, and multi-factor, with a FastAPI and Next.js sign-in starter. Use when adding, changing, or reviewing login, logout, sessions, users, roles, permissions, password reset, or SSO. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "NIST SP 800-63B-4"
    - "OWASP Authentication, Password Storage, Session Management, Forgot Password, CSRF, Authorization, Multifactor cheat sheets"
    - "getsentry security-review references (Apache-2.0); wshobson auth-implementation-patterns, secondsky csrf-protection (MIT)"
    - "better-auth/skills; openai/skills FastAPI security spec; redhatproductsecurity/prodsec-skills (Apache-2.0)"
---

# Auth Best Practices

The server decides who someone is and what they may do, on every request. The project's code and `AGENTS.md` win over this skill.

## STOP: read the references first

**This page alone is not enough for any task.** Before your first edit, command, or answer about the task:

1. Find **every** row below that matches. Usually several do.
2. Open each of those files now, in full. What you remember about security does not count.
3. Write `References read: <files>` before your first change.
4. If a file or skill cannot be opened, stop and say so.

A neighbouring skill that is not installed, or does not match this stack, is not a blocker: say so and follow the project.

| If the task involves | Read |
|---|---|
| Storing or checking passwords, password rules | `references/passwords.md` |
| Sessions, cookies, tokens, logout, CSRF | `references/sessions.md` |
| Sign-in, lockout, password change or reset, creating or disabling users | `references/account-flows.md` |
| Roles, permissions, who may see or change what | `references/authorization.md` |
| Google or Microsoft sign-in, SSO, one-time codes, passkeys | `references/sso-and-mfa.md` |
| Writing or reviewing auth tests | `references/testing.md` |
| A new project's sign-in | all of the above |
| Adding sign-in to a FastAPI or Next.js project | also `assets/README.md` |

   Wrong: write a login endpoint from memory
   Correct: `References read: passwords.md, sessions.md, account-flows.md, testing.md`, then write it

## When to use

**Use when:** anything about identity, sessions, accounts, or permissions.

**Do not use when:** only handling API keys between servers you own (project decision); general headers and secrets (an app conventions or deployment skill).

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Passwords, sessions, accounts, permissions | Error body, logging format (app conventions skill) |
| Which requests are refused, and with what | Other framework code (framework skill) |
| Security events to record | HTTPS and the proxy (deployment skill) |

## Skill instructions

### Conventions

Apply these to a new project. In an existing one, keep its method and ask before changing it.

| Topic | The way |
|---|---|
| Build or reuse | The framework's own auth if it has one; else what follows |
| Browser sessions | Random token in a cookie, session stored on the server. No JWT in the browser |
| Cookie | `__Host-session; Secure; HttpOnly; SameSite=Lax; Path=/` |
| Passwords | Argon2id; at least 15 characters (8 with multi-factor); no composition rules or expiry |
| Timeouts | 60 minutes idle, 12 hours in total; adjust to the risk |
| CSRF | Framework protection; else refuse unsafe requests from another origin |
| Failed sign-ins | One generic message; growing delay per account after 5 |
| Reset | Single-use code, stored hashed, 1 hour; by email, or handed over by an admin |
| Accounts | Created by an administrator; no open registration unless asked |
| First admin | A command run on the server |
| Roles | Few (`admin`, `member`), checked in one place, plus ownership in the query |

   Wrong: a JWT in `localStorage` that stays valid after logout
   Correct: a server-side session that logout deletes

### Rules that always apply

1. **Deny by default.** Every route needs sign-in unless it is listed as public.
2. **Authorize on the server, per object.** Hiding a button is not a control.
3. **Never take identity, owner, or role from the request.**
4. **Use maintained libraries** for hashing, tokens, and protocols. Invent no scheme.
5. **Never log or return** passwords, hashes, tokens, session IDs, or codes.
6. **Ask before changing how people sign in**, or removing a check.
7. **Never leave a fake user** or a default password outside tests.

   Wrong: `if request.json["is_admin"]: allow()`
   Correct: read the role from the signed-in user's record

### Procedure

1. Read the matching references (top of this page).
2. State the method, the roles, and who may do what, before writing code.
3. If the stack matches `assets/`, start from it. Copy the files the way `assets/README.md` says, merge instead of overwriting changed files, and state what you left out.
4. Otherwise, write the refusal tests first (`references/testing.md`), then implement.
5. Run the tests, then request a security review of the change.

   Wrong: write sessions from scratch in a project that matches the starter
   Correct: copy `assets/fastapi/`, adapt roles and public routes, run its tests

## Checklist

- [ ] `References read:` names every matching file, and each was opened in this task.
- [ ] Every non-public route refuses a request with no session.
- [ ] Another user's data is refused, in lists and counts too.
- [ ] Sign-in failures look the same for every cause.
- [ ] Logout and password change end sessions on the server.
- [ ] Cross-site changes are refused.
- [ ] No secret appears in logs, responses, or the repository.
- [ ] Security events are recorded.
