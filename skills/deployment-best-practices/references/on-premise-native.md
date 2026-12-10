# On-premise native (no containers)

Choose this only when containers are not allowed or the team cannot support them. You then own runtime versions, services, and the proxy by hand. Files: `assets/native/` (Linux with systemd). Prepare the machine with `server-setup.md`, without the Docker part. On a Windows server, provide Linux first (`windows-wsl.md`).

## Layout

| Path | Holds |
|---|---|
| `/srv/app/repo` | A clone used only to extract a commit |
| `/srv/app/releases/<sha>` | One built release |
| `/srv/app/current` | Link to the running release |
| `/etc/app/api.env` | Settings and secrets; root, mode 600 |
| `/usr/local/lib/app` | Deploy and backup scripts; only root can write |
| `/var/backups/app` | Dumps, before they are copied away |

## Rules

1. Match the versions CI tests: Python 3.14, Node 24, the same Postgres major. Install runtimes for the system, not through a personal version manager such as `nvm`.
2. Run the apps as a dedicated user with no login shell. Never as root.
3. systemd supervises them: `Restart=on-failure`, `enable` for boot. Not `nohup`, `screen`, or an open terminal.

   Wrong: `nohup fastapi run app/main.py &`
   Correct: `systemctl enable --now app-api`

4. Apps and Postgres listen on `127.0.0.1`. Only the proxy faces the network.
5. One folder per release. Build beside the running app, then switch the link. Never `git pull` in the running folder.

   Wrong: `cd /srv/app && git pull && npm run build && systemctl restart app-web`
   Correct: `deploy.sh <sha>` builds `releases/<sha>`, then moves `current`

6. Root never runs a script that the app user can edit.
7. Build from lockfiles (`uv sync --locked`, `npm ci`) from the commit that CI passed.
8. The build needs disk and memory beside the running app. Check `df -h` and `free -h` first.

## Upgrades you now own

| Component | How |
|---|---|
| OS and Caddy security fixes | Automatic updates; check the app after reboots |
| Python, Node | Change CI and the server in the same release |
| Postgres minor | Package update, then restart |
| Postgres major | A planned migration: dump and restore, or `pg_upgrade`, rehearsed first |

## Commands

| Need | Command |
|---|---|
| State | `systemctl status app-api app-web caddy postgresql` |
| Logs | `journalctl -u app-api -f` |
| Restart | `systemctl restart app-api` |
| Why it stopped | `journalctl -u app-api -n 100 --no-pager` |
| Check unit files | `systemd-analyze verify /etc/systemd/system/app-*.service` |

After editing a unit, run `systemctl daemon-reload`. Limit log disk use with `SystemMaxUse=` in `/etc/systemd/journald.conf`. For the web server and HTTPS, see `web-server.md`.
