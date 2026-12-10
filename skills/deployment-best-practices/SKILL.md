---
name: deployment-best-practices
description: "Deploy and run web apps of any stack (starter files for FastAPI, Next.js, and Postgres) on-premise (Linux, Windows through WSL, Docker Compose or native systemd) or in the cloud: server setup, Dockerfiles, CI/CD, web server (Caddy, nginx), HTTPS and certificates, secrets, releases, rollback, backups, restore, monitoring, client installations, and outages. Use when deploying or releasing, preparing a server, writing Dockerfiles, compose files, or workflows, launching, delivering to a client, or fixing a failed deploy or production problem. Requires reading the matching reference files before acting."
metadata:
  sources:
    - "addyosmani/agent-skills shipping-and-launch, ci-cd-and-automation, observability (MIT)"
    - "affaan-m/ecc deployment-patterns, docker-patterns, production-audit (MIT)"
    - "github/awesome-copilot github-actions-hardening, github-actions-efficiency (MIT)"
    - "magnus919/agent-skills production-readiness, docker-compose (MIT)"
    - "wondelai/skills release-it; rampstackco backup-and-DR, monitoring (MIT)"
    - "peterbamuhigire/linux-skills hardening, troubleshooting (MIT)"
    - "josiahsiegel docker-security-guide; wshobson/agents pipeline, runbooks, secrets (MIT)"
    - "Docker, Microsoft WSL, uv, FastAPI, Next.js, GitHub Actions, Caddy, Postgres docs"
---

# Deployment Best Practices

Ship every project the same way: CI checks each commit, a release is exactly that commit, data is backed up before it changes, and every release can be undone. `assets/` holds the canonical files. The project's code and `AGENTS.md` win over this skill.

## STOP: read the references first

**This page alone is not enough for any task.** Before your first edit, command, or answer about the task:

1. Find the strategy row **and** every task row below that match. Usually several do.
2. Open each of those files now, in full. What you remember about the topic does not count.
3. Write `References read: <files>` before your first change.
4. If a file or skill cannot be opened, stop and say so. Do not continue without it.

A neighbouring skill that is not installed, or does not match this stack, is not a blocker: say so and follow the project.

| Where it runs | Read | Files |
|---|---|---|
| On-premise Linux, Compose | `references/on-premise-compose.md`, `references/containers.md` | `assets/starter/` |
| A Windows machine | `references/windows-wsl.md`, then the Compose row above | `assets/windows/`, `assets/starter/` |
| On-premise, no containers | `references/on-premise-native.md` | `assets/native/` |
| Cloud (VM, managed database, platform) | `references/cloud.md`, `references/containers.md` | `assets/starter/` |

| If the task involves | Read |
|---|---|
| A new or unprepared server, SSH, firewall, installing Docker | `references/server-setup.md` |
| Dockerfiles, compose, environment variables | `references/containers.md` |
| Web server, reverse proxy, domain names, HTTPS, certificates (any strategy) | `references/web-server.md` and `assets/starter/{caddy/,certs.sh,compose.office.yaml}` or `assets/nginx/` |
| Secrets, exposure, hardening, a leak, password rotation | `references/security.md` |
| CI workflows, publishing images, failing or slow pipelines | `references/ci-cd.md` and `assets/starter/.github/` |
| Releasing, migrations at release time, rollback, hotfix | `references/releasing.md` and the setup's `deploy.sh` |
| Going live, "is it production ready" | `references/launch.md` |
| A client's server, offline delivery, upgrades, support | `references/client-delivery.md` |
| Logs, uptime, alerts, capacity | `references/monitoring.md` |
| Backups, restore, disaster recovery | `references/backups.md` |
| Anything broken, slow, or down | `references/troubleshooting.md` |
| Schema or data changes | also load a database skill, if installed |
| A new project's whole deployment | its strategy row, `web-server.md`, `ci-cd.md`, `releasing.md`, `security.md`, `backups.md`, `monitoring.md`, `launch.md` |

   Wrong: write a Dockerfile or restart a production service from memory
   Correct: `References read: on-premise-compose.md, containers.md`, then compare with `assets/starter/`

## When to use

**Use when:** preparing servers, containerizing, setting up CI/CD, releasing, rolling back, launching, delivering to clients, or running and repairing an app in production.

**Do not use when:** only changing application code. For Kubernetes, serverless, or a managed platform, keep the CI, release, and backup rules, read `references/cloud.md`, and take the rest from the platform's documentation.

## Project conventions

None. This skill works in any project. The project's `AGENTS.md` and code take priority over it.

## Owns / Does not own

| Owns | Does not own (owner) |
|---|---|
| Servers, images, compose, proxy, settings per environment | Application code and its settings class (framework skill) |
| CI workflows and published images | Which tests to write (testing workflow) |
| Release order, rollback, health checks, launch gate | Migration safety, query and engine tuning (database skill) |
| Logs, alerts, backup schedule and restore | Hosting provider, domain, budget, accepted risk (user decision) |

## Skill instructions

### Choose the strategy first

Read it from the project. If the project does not say and you cannot tell where it will run, ask.

| Where | Strategy | Use when |
|---|---|---|
| On-premise | **Compose on Linux** | Default for your own or a client's hardware |
| On-premise Windows | **WSL 2 + Docker Engine** | The machine runs Windows. Proven on Windows 11 Pro; Windows Server is not proven |
| On-premise | **Native** (systemd) | Containers are not allowed or cannot be supported |
| Cloud | **Compose on one VM** | Default for the cloud |
| Cloud | Compose with a managed database | Data loss or downtime costs more than the service |
| Cloud | Platform, container service, Kubernetes | A named need that one VM cannot meet |

   Wrong: write a Compose setup when the server policy forbids containers
   Correct: `Strategy: on-premise native`, then use `assets/native/`

### Conventions

Apply these to new projects. In an existing project, follow its setup and do not convert it unasked.

| Topic | Convention |
|---|---|
| Repository | `api/`, `web/`, and `compose.yaml` at the root |
| Server | One Linux server or VM; app in `/srv/app` |
| Web server | Caddy (nginx only when required): `/api/*` and `/health` to the API, the rest to the web app |
| Releases | Identified by commit SHA: an image per app published by CI, or a native release folder |
| Settings | Environment variables; one secrets file on each machine, listed in `.env.example` |
| Health | `GET /health` is public and fails when the database is unreachable |
| Scripts | `deploy.sh <sha>`, `backup.sh`, `restore-test.sh`, `support.sh`, `bundle.sh` |

   Wrong: `docker compose up -d --build` on the server after `git pull` (untested build, no old image)
   Correct: CI publishes `:<sha>`, and the server runs `bash deploy.sh <sha>`

### Other stacks

The rules hold for any stack. The files in `assets/` are written for FastAPI, Next.js, and Postgres. Keep the service names `api`, `web`, and `db`, and replace only what differs.

| Part | The stack must provide | Files to change |
|---|---|---|
| API or web app | A Dockerfile: non-root, one port, a health check | its `Dockerfile`, `compose.yaml`, `caddy/routes.caddy` |
| Health | `GET /health` that fails when the database is unreachable | the application |
| Migrations | One command that runs and exits | the `migrate` service, `support.sh` |
| Database | Dump and restore commands | the `db` service, `backup.sh`, `restore-test.sh` |
| CI | Lint, tests, and build commands | `.github/` |
| Native | Build and start commands | `assets/native/` |

   Wrong: write a new release process because the API is not FastAPI
   Correct: replace the Dockerfile, health check, and migrate command; keep `deploy.sh` and the rules

### Rules that always apply

1. **Ask before touching production.** A request to write deployment files is not permission to deploy, restart, migrate, restore, or change a firewall.
2. **Look before you change.** Read state and logs first, and know how to get back in and undo.
3. **No secret in git, an image, logs, chat, or a support file.** If one leaks, rotate it.
4. **Release only what CI passed.** No edits to code on the server or inside containers.
5. **Every release has a way back** that you can state before you start.
6. **Back up before data changes**, and keep the old code working with the new schema.
7. **Never delete volumes to fix a problem.** `docker compose down -v` erases the database and certificates.
8. **Prove it from outside.** Ports, certificate, health, and reboot are checked as a user's machine sees them.
9. **Keep it small.** No Kubernetes, blue-green, or service mesh for one server without a measured need.

   Wrong: `docker compose down -v && docker compose up -d` to clear an error
   Correct: read `docker compose logs`, find the cause, and keep the volumes

### Procedure

1. Read the matching references (top of this page).
2. State the strategy, the target server or environment, and what you are allowed to change.
3. New setup: copy `assets/starter/` into the repository root (native: copy `assets/native/` into `deploy/`, and take `.github/` from the starter). Follow its `README.md`. Do not overwrite existing files.
4. Existing setup: read its compose files, Dockerfiles, workflows, notes, and release log first.
5. Check what you wrote. Compose: `docker compose config --quiet`, build, start, request `/health`. Native: `bash -n`, `systemd-analyze verify`, `caddy validate`.
6. Report what you ran, what it showed, and what you did not run.

## Checklist

- [ ] `References read:` names every matching file, and each was opened in this task.
- [ ] The strategy and target are stated, and the checks in step 5 pass, or you said what was not run.
- [ ] No secret is in the repository, an image, or your output; every variable is listed in `.env.example`.
- [ ] Only the proxy is reachable from the network.
- [ ] CI runs the checks; for Compose, it publishes images only from `main`.
- [ ] Migrations run once, on purpose, after a backup, and the old code survives them.
- [ ] The rollback command and the previous version are named.
- [ ] After a release: `/health` passes, a main flow reads and writes, logs show no new errors.
- [ ] Backups leave the server, and a restore was tried.
- [ ] Nothing was changed on a server without permission.
