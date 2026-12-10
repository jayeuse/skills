# Logging and audit

Two different things. Logs explain what the system did and are thrown away. The audit log records who changed what and is kept.

## Application logs

1. Structured lines to standard output; the platform collects them.
2. Fields: time (UTC), level, event name, request ID, user ID, route, status, duration.
3. One request ID per request, returned in `X-Request-ID`, included in error bodies, passed to other services.
4. `error`: someone may need to act. `warning`: handled, but watch it. `info`: a normal significant event.
5. Log an unexpected error once, with its trace, where it is finally handled.
6. A failure to log must not fail the request.

Never log: passwords, tokens, session IDs, reset codes, keys, connection strings, card data, sensitive personal data, or whole request bodies. Pass user text as a field, not into the message, so it cannot forge lines.

Always log: sign-in success and failure, refused permissions, password and role changes, admin actions, exports, startup and shutdown.

   Wrong: `log.info(f"login {email} {password}")`
   Correct: `log.info("auth.login_failed", user_id=user_id)`

## Audit log

Add it when someone will later ask "who did this?": money, permissions, deletions, exports, approvals, admin actions.

| Field | Content |
|---|---|
| `id`, `occurred_at` | Set by the server |
| `actor_id` | The user, or the job |
| `action` | `invoice.approve` |
| `target_type`, `target_id` | What was changed |
| `outcome` | success or failure |
| `request_id` | Link to the logs |
| `changes` | Before and after, from an allowlist of fields |

1. Write it in the **same transaction** as the change, so neither exists without the other.
2. Append only. The application's database role cannot update or delete it.
3. No cascading foreign keys: history outlives the rows it names.
4. Reading it needs its own permission.
5. Decide how long to keep it, with whoever owns the data.

Metrics and tracing: not by default. Add them for a question that logs cannot answer.
