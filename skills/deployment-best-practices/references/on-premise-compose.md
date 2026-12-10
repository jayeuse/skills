# On-premise with Compose

Your hardware or the client's. Prepare the machine with `server-setup.md` (Windows: `windows-wsl.md` first), use `assets/starter/`, then apply these.

## Ask before installing

| Question | Why it matters |
|---|---|
| Who owns the server, its backups, and its restarts? | Otherwise nobody does |
| Can it reach the internet? Through a proxy? | Pull from a registry, or an offline bundle |
| What name will users type, and who manages DNS? | Certificates and bookmarks |
| Does the organization issue certificates? | The HTTPS method |
| How do we get access for support? | VPN, a visit, or support bundles only |
| What else runs on the machine? | Port, disk, and memory conflicts |

## The machine

1. A Linux server or VM that stays on. A person's PC is not a server.
2. Enable Docker at boot, reboot once, and confirm that the app returns.
3. Give it a fixed address and a DNS name.
4. Put it on a UPS, and know who replaces a failed disk.

## Network

1. Do not expose the app to the internet unless that is the requirement. For remote work, use the organization's VPN, not a forwarded port.
2. Releases need only outbound access: the server pulls; CI never connects in.
3. Docker's default networks (`172.17.0.0/16` and up) can collide with the client's LAN or VPN, and then some users cannot reach the server. Set another range in `daemon.json` before the first start:

```json
{ "default-address-pools": [{ "base": "10.200.0.0/16", "size": 24 }] }
```

4. Behind a corporate proxy, set it for the Docker daemon (`"proxies"` in `daemon.json`), not only in your shell.

## HTTPS

An office server usually has a private name, so certificates need a decision before you install. Read `web-server.md`.

## No internet on the server

Docker itself must get there first. Bring the Docker Engine `.deb` packages for that Ubuntu release (Docker documents installing from packages), and rehearse the whole install on a machine with its network off.

1. On a connected machine at the release commit: `IMAGE_REPO=ghcr.io/owner/repo bash bundle.sh <sha>`. It packs the app images, Caddy, Postgres, config, scripts, and checksums into one file.
2. Move the file. On the server: unpack, `sha256sum -c SHA256SUMS`, copy the files into `/srv/app` (keep its `.env`), `docker load -i images.tar`, then `bash deploy.sh <sha>`.
3. Base images get security fixes only when you ship them. Plan a release for that even with no code change.
