# Native deployment (Linux, systemd)

For a server where containers are not allowed. Same repository layout and release order.

## On the server, once

1. Install from their official sources: Postgres, Node 24, uv (in `/usr/local/bin`), Caddy, git.
2. `sudo useradd --system --create-home --home-dir /srv/app --shell /usr/sbin/nologin app`
3. As `app`: clone the repository to `/srv/app/repo` with a read-only deploy key.
4. Create the database and an `app` role that owns it, with a new password.
5. Put `api.env.example` at `/etc/app/api.env` with that password. `chown root:root`, `chmod 600`.
6. Copy `app-api.service` and `app-web.service` to `/etc/systemd/system/`, then
   `sudo systemctl daemon-reload && sudo systemctl enable app-api app-web`
7. Copy `Caddyfile` to `/etc/caddy/Caddyfile`, set the name, `sudo systemctl reload caddy`.
8. Install the scripts where only root can change them. Root runs them, so never run them from `/srv/app`:
   `sudo install -D -m 755 -t /usr/local/lib/app deploy.sh backup.sh`
9. Daily backup in root's cron: `0 2 * * * bash /usr/local/lib/app/backup.sh`
   Then copy `/var/backups/app` to another machine, also on a schedule.

## Each release

```bash
sudo bash /usr/local/lib/app/deploy.sh <full-sha>
```

Roll back (code only):

```bash
sudo ln -sfn /srv/app/releases/<old-sha> /srv/app/current.next
sudo mv -T /srv/app/current.next /srv/app/current
sudo systemctl restart app-api app-web
```

Keep the last few folders in `/srv/app/releases`. Delete older ones by hand.

## Changes to the shared CI

Remove the `images` job and add `- run: npm run build` to the `web` job.
