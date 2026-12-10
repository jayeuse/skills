# Troubleshooting and incidents

## First, look without changing

```bash
docker compose ps --all
docker compose logs --tail=100 api web caddy db
tail -n 5 releases.log
df -h; free -h
```

Native: `systemctl status`, `journalctl -u app-api -u app-web -n 100`. Ask what changed, and when.

## Symptoms

| Symptom | Check | Usual cause and fix |
|---|---|---|
| 502 from the proxy | `ps`, API and web logs | App crashed or unhealthy; read its first error |
| Container restarts forever | `logs <service>` from the start | Missing setting, bad migration state, permissions |
| Exit code 137 | `docker inspect <id> --format '{{.State.OOMKilled}}'` | Out of memory; find the cause before raising limits |
| `unhealthy` but running | `docker inspect <id> --format '{{json .State.Health}}'` | Dependency down, probe tool missing, slow start |
| API cannot reach the database | `db` logs, `DATABASE_URL` | `localhost` instead of `db`; password changed only in `.env` |
| Alembic "Can't locate revision" | `alembic current` | Older code on a newer database; deploy the newer code, do not downgrade blindly |
| No certificate, or a browser warning | Web server logs | DNS, ports, trust, expiry (`web-server.md`) |
| Port already allocated | `ss -tlnp` | Another service or an old project holds it |
| Disk full | `df -h`, `docker system df` | Old images, logs, dumps, uploads |
| Works on the server, not for users | From a user's machine: name, port, certificate | DNS, firewall, Docker subnet overlap, untrusted certificate |
| Slow after a release | Logs, database activity | A new query or a missing index (database skill) |
| Changed `.env`, nothing happens | | `restart` keeps old values; use `up -d` |

## Freeing disk safely

1. `docker image prune -a --filter "until=720h"` removes old unused images. Keep the previous release, above all where the server cannot pull.
2. Never `docker system prune --volumes`, `docker volume prune`, or `down -v` on a server.
3. Check the backup folder and uploads before you delete anything.

## During an incident

1. One person decides. Note times and every command.
2. Restore service first (often: roll back), then find the cause.
3. Change one thing at a time and check the effect.
4. Tell affected people early: what is broken, what you are doing, when you report next.
5. Before anything destructive, back up the current state and ask.

   Wrong: reinstall Docker and recreate volumes because the site is down
   Correct: read the logs, roll back the release that started it, keep the data

## Afterwards

Write: what users saw, the timeline, the cause, why it was not caught, and one or two changes with owners. No blame. Add a test, check, or alert for it.
