# Deployment starter

One repository, one server, Docker Compose.

```
api/   the FastAPI starter, plus Dockerfile and .dockerignore from here
web/   the React starter, plus Dockerfile and .dockerignore from here
compose.yaml  caddy/  deploy.sh  backup.sh  .env.example  .github/
```

Delete `api/.github/` and `web/.github/`. GitHub reads only the root `.github/`.
Commit `api/uv.lock` and `web/package-lock.json`; the images need them.

## On your computer

```bash
cp .env.example .env          # set POSTGRES_PASSWORD
export IMAGE_TAG=local
docker compose build api web
docker compose run --rm migrate
docker compose up -d
```

Open `http://localhost/notes`. The API's health is at `http://localhost/health`.

## On the server, once

1. Install Docker. Point the domain's DNS at the server. Open ports 22, 80, 443.
2. Clone the repository. Create `.env` (domain, image repo, new password). `chmod 600 .env`.
3. If the images are private: `docker login ghcr.io` with a token that can only read packages.
4. Add a daily backup to cron, and copy `backups/` to another machine:
   `0 2 * * * cd /srv/app && bash backup.sh`
5. Add an outside uptime check on `https://<domain>/health`.

## Other scripts

| Script | Use |
|---|---|
| `bash restore-test.sh backups/<file>.dump` | Prove that a backup restores |
| `bash support.sh` | Collect facts for a support request (no secrets file) |
| `IMAGE_REPO=... bash bundle.sh <sha>` | Pack a release for a server with no internet |

## Each release

```bash
git fetch && git checkout <sha>   # config and images from the same commit
bash deploy.sh <sha>
```

To go back: `git checkout <old-sha>`, then
`IMAGE_TAG=<old-sha> docker compose up -d --no-build --wait`, then set `IMAGE_TAG` in `.env`.
Do not run `deploy.sh` for this: old code cannot run migrations it does not know.
