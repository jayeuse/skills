# Deployment security

Application security is in the framework skills. This is what deployment can break or protect.

## Exposure

1. Only the proxy is reachable. Check from another machine, not from the config file.
2. Not public: database, API docs, admin tools, metrics, the Docker API.
3. Debug mode and SQL echo are off. Error responses show no stack trace.
4. Security headers and a body size limit at the proxy. Content Security Policy per the React skill.
5. Rate-limit login, registration, and password reset in the application or at an edge service. Caddy has no built-in rate limiter.

## Secrets

| Where | Rule |
|---|---|
| Repository | Never. `.env.example` has names only |
| Image | Never (`ARG`, `ENV`, copied files) |
| Server | `.env` or `/etc/app/api.env`, mode 600 |
| CI | GitHub secrets, per environment, least scope |
| Chat, tickets, logs, support bundles | Never |

1. Different secrets in every environment and for every client.
2. Keep a list: name, where it is set, who can issue it, expiry. Not the values.
3. `docker inspect` shows environment variables. If people without root-level trust can use Docker, use Compose `secrets:` files.
4. Turn on GitHub secret scanning with push protection where the plan allows it.

## A leaked secret

1. Rotate it first. Removing it from git does not make it safe.
2. Then remove it, check for use in logs, and record what happened.

## Rotating the database password

`POSTGRES_PASSWORD` applies only when the volume is first created.

1. Change it in the database: `docker compose exec db psql -U app -c '\password app'`.
2. Put the same value in `.env`.
3. `docker compose up -d api`, then check `/health`.

   Wrong: edit `.env` and restart (the database keeps the old password and the API cannot sign in)
   Correct: database first, then `.env`, then recreate the service

## Updates and scanning

1. Dependabot for packages, images, and actions. Merge security updates within days.
2. Rebuild and release at least monthly, so base image fixes reach the server.
3. Scan dependencies and images on a schedule (for example `pip-audit`, `npm audit`, Trivy, or Docker Scout). Act on high findings that have a fix; record accepted ones with a date.
4. Do not pipe remote scripts into a shell on a server (`curl ... | sh`).

## Access

1. Named accounts, keys or multi-factor, removed when a person leaves.
2. At a client site, use the access they grant. Leave no account, key, or tunnel of yours behind without written agreement.
