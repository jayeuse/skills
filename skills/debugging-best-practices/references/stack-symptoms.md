# Where to look in this stack

Read the section for the layer that fails. For production services, a deployment skill has the commands, if installed.

## Browser, React, Next.js

| Symptom | Check first |
|---|---|
| Blank page or crash | Browser console, then the server terminal (server components log there) |
| Request fails | Network tab: URL, status, response body, request ID |
| Hydration mismatch | Values that differ between server and browser: time, random, `window`, locale |
| Old data after a change | Query keys and invalidation, then caching |
| Works in `dev`, fails in `build` | Build-time variables, static rendering; reproduce with `build` and `start` |
| Odd results that make no sense | Stale `.next` cache; remove it once and retry |

## FastAPI and Python

| Symptom | Check first |
|---|---|
| 500 | The traceback in the server log, found by request ID |
| 422 | The response body names the field; compare with the schema |
| 401 or 403 | Which dependency raised it; cookie or header actually sent |
| 404 for data that exists | The owner or tenant filter in the query |
| Update "does nothing" | Fields silently ignored by the update model |
| Hangs | A blocking call inside `async def`, or an exhausted connection pool |

Tools: `uv run pytest path::test -x`, `--pdb`, `--lf`, `breakpoint()`.

## Database

| Symptom | Check first |
|---|---|
| Wrong or missing rows | Run the actual SQL by hand; joins that multiply or drop rows |
| Fast locally, slow with real data | `EXPLAIN (ANALYZE, BUFFERS)` on realistic volume; missing index; N+1 |
| Stuck writes | Locks and long transactions (`pg_stat_activity`) |
| "relation does not exist" | Migration not applied to **this** database; check the connection string |

`EXPLAIN ANALYZE` runs the statement. Never on a write against real data.

## CI only

1. Read the first failing step's log (`gh run view <id> --log-failed`).
2. Run the exact CI command locally.
3. Compare: tool versions, environment variables, lockfile, case of file names (Linux is case-sensitive), time zone, parallelism, a service that is not ready.
4. If the base branch fails the same way, it is "not ours": show the run.

## Windows and WSL

| Symptom | Cause | Fix |
|---|---|---|
| `\r: command not found`, or a script breaks on its first line | CRLF line endings | Save as LF; `.gitattributes` with `*.sh text eol=lf` |
| Git Bash turns `/home/x` into `C:/Program Files/Git/home/x` | Path conversion | `MSYS_NO_PATHCONV=1` for that command |
| Reloader misses changes, installs are very slow | Project on the Windows drive used from Linux, or the reverse | Keep the project on the same side as the tools |
| Works in WSL, not from Windows tools | Two separate installs, home folders, and environment variables | Check which binary runs (`which`, `Get-Command`) |
| A list setting works on Linux only | Windows uses `;` where Linux uses `:` | Check the platform's separator |

## Containers

`docker compose ps --all`, then `logs`, then the health check output. A changed `.env` needs `up -d`, not `restart`. Inside a container `localhost` is that container.
