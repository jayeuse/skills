# Containers, proxy, and settings

For every Compose setup. The settings rules also apply to native.

## Images

1. Multi-stage: build tools stay in the build stage.
2. Pin the base image to a version (`python:3.14-slim`, `node:24-slim`, `caddy:2`, `postgres:18`). Never `latest`.
3. Copy the lockfile and install **before** copying code, so the install layer stays cached. Fail on a stale lockfile (`uv sync --locked`, `npm ci`).
4. Run as a non-root user.
5. Keep a `.dockerignore` that excludes `.env*`, dependencies, and build output.
6. Use the exec form of `CMD`, so the process receives the stop signal.
7. Never pass a secret with `ARG` or `ENV`. Both stay in the image. For a build that needs one, use `RUN --mount=type=secret,id=...`.

   Wrong: `COPY . .`, then `RUN uv sync`, then `CMD fastapi run app/main.py` as root
   Correct: lockfile first, `uv sync --locked --no-dev`, `USER app`, `CMD ["fastapi", "run", "app/main.py"]`

## Next.js and React

1. Next.js: `output: "standalone"`, and copy `.next/static` and `public` beside it.
2. `NEXT_PUBLIC_*` values and `rewrites` are fixed at **build** time. One image serves every environment only if nothing environment-specific is in them. The proxy routes `/api/*`, so the browser needs no API address.
3. Vite: build static files and let the proxy serve them with a fallback to `index.html`. No Node server.

## Compose

1. Publish ports only on the proxy. Services reach each other by service name and container port (`db:5432`), never `localhost`.
2. Every long-running service gets `restart: unless-stopped` and rotating logs.
3. Give each service a healthcheck that its image can run, and `depends_on` with `condition: service_healthy`. Without it, Compose waits only for the start. Do not use `sleep` as readiness.
4. Fail early on a missing setting: `${NAME:?message}`. A shell variable overrides `.env`; write `$$` for a literal dollar. Inspect the result with `docker compose config`, and do not paste that output anywhere: it contains the secrets.
5. `compose.override.yaml` loads automatically. Do not leave development extras where a server will pick them up.
6. Keep data in named volumes. Postgres 18+ mounts `/var/lib/postgresql`; 17 and older mount `/var/lib/postgresql/data`. The wrong path loses data when the container is recreated.
7. A Postgres major version change is a data migration, not a tag edit. The starter tells Dependabot to skip it.
8. `docker compose restart` does **not** apply changed variables. Use `docker compose up -d <service>`.
9. Do not mount source code in production.

## Hardening

The starter's app containers use these. Keep them.

```yaml
init: true                                # reaps processes, forwards signals
cap_drop: [ALL]                           # a non-root app on a high port needs none
security_opt: ["no-new-privileges:true"]
```

1. Add `read_only: true` with `tmpfs` for writable paths where the app allows it. Test uploads and caching first (Next.js writes a cache).
2. Do not add these to `db` or `caddy` without testing; they need some capabilities.
3. Never `privileged: true`, host networking, or the Docker socket.
4. Set `mem_limit` only after you measure real use with `docker stats`.

## Web server

The proxy, HTTPS, and certificates are in `web-server.md`. Trust forwarded headers (`FORWARDED_ALLOW_IPS`) only while clients cannot reach the API directly.

## Settings

1. The same image runs everywhere. Only environment variables differ.
2. List every variable in `.env.example` with a safe or empty value.
3. Validate settings at startup and refuse to start when one is missing. No fallback secrets.

   Wrong: `secret_key: str = "dev-secret"` (production starts with a public key)
   Correct: `secret_key: str` (startup fails until it is set)
