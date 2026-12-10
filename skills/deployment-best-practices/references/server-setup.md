# Preparing a Linux server

For a new Ubuntu LTS server: on-premise, cloud VM, or the distro inside WSL. On other distributions, keep the rules and use their packages.

## Before you change anything

1. Get approval for this server. Find out who owns it and what already runs on it (`ss -tlnp`, `docker ps`, `systemctl list-units --type=service`).
2. Keep a second way in (provider console, physical access, or a second SSH session) before you touch SSH or the firewall.
3. Change one thing, test it, then continue. Write each step into the server notes.

## Base system

1. Update packages, set the time zone to UTC, and confirm the clock syncs: `timedatectl`.
2. Turn on automatic security updates: `sudo apt install unattended-upgrades && sudo dpkg-reconfigure -plow unattended-upgrades`. Decide who reboots when an update needs it (`/var/run/reboot-required`).
3. Create one named admin account per person, with `sudo`. Do not share a login.

## SSH

1. Install your public key and **prove that key login works in a second session**.
2. Add `/etc/ssh/sshd_config.d/00-hardening.conf`. The first value `sshd` reads wins, so the name must sort before `50-cloud-init.conf`.

```
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
```

3. `sudo sshd -t`, then `sudo systemctl reload ssh`. Check the real result with `sudo sshd -T`.

   Wrong: edit, restart, and log out to test
   Correct: keep the first session open until a second login succeeds

## Firewall

1. Allow only what is needed: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. Allow SSH **before** you enable it.
2. **Docker publishes ports around `ufw`.** A `ports:` entry is open to the network whatever `ufw` says. Publish only the proxy; bind anything else to `127.0.0.1:`.
3. Also use the network's or provider's firewall. It does not depend on this machine.

## Docker Engine

1. Install Docker Engine and the Compose plugin from Docker's apt repository (docs.docker.com/engine/install/ubuntu). Do not use the `get.docker.com` convenience script or Docker Desktop on a server.
2. `/etc/docker/daemon.json`:

```json
{ "log-driver": "local", "live-restore": true }
```

`local` rotates logs (the default `json-file` can fill the disk). `live-restore` keeps containers running while the daemon restarts for patch updates.

3. `sudo systemctl enable --now docker`, then `docker compose version`.
4. Membership of the `docker` group is root access. Add only people who may have root.
5. Never expose the Docker API on TCP, and never mount `/var/run/docker.sock` into an app container.

## The application folder

1. Put it in `/srv/app`, owned by the account that deploys.
2. Create `.env` there from `.env.example`, `chmod 600`. Generate secrets on the server: `openssl rand -hex 32`.
3. Private images: `docker login ghcr.io` with a token that can only read packages. Record its expiry date where someone will see it.

## Done when

- [ ] A reboot brings Docker and the app back with no manual step.
- [ ] From another machine, only the intended ports answer.
- [ ] Password login over SSH is refused.
- [ ] The server notes say: address, owner, how to get in, what runs, where backups go.
