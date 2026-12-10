# Cloud deployment

## Compose on one virtual machine (default)

Any provider's VM. Prepare it with `server-setup.md`, use `assets/starter/`, then apply these.

1. Start with 2 vCPU, 4 GB, and SSD, then measure. Building on a small VM can exhaust memory and take the app down, so build in CI.
2. Use a reserved (static) public address, and point the domain's `A` record (and `AAAA` if used) at it. HTTPS fails until DNS is correct.
3. Provider firewall: 80 and 443 open; 22 only from known addresses or a VPN. Never 5432.
4. Send backups to object storage in another account or region, with a key that can write but not delete, and versioning or object lock on. Disk snapshots help, but are not your only database backup.
5. Prefer the provider's instance role over access keys stored on the machine.
6. Turn on multi-factor login for the provider account. It can delete everything.
7. Set a spending alert on the first day.
8. Write down how the VM was created, so you can create it again.

## Compose with a managed database

Use this when losing the VM or a day of data costs more than the database service.

1. Remove the `db` service, its volume, and the `depends_on` entries for it.
2. Set `DATABASE_URL` from `.env`, with TLS required (`?sslmode=require` or stricter).
3. Allow connections only from the VM or its private network.
4. `backup.sh` no longer applies: turn on the provider's point-in-time recovery, remove the call in `deploy.sh`, test a restore, and keep a periodic dump outside the provider.
5. Check the service's connection limit against workers times pool size.

## Other options

Move only for a need you can name. Keep the CI checks, release order, health check, and rollback rules.

| Option | Pick it when | Watch for |
|---|---|---|
| Managed platform (Vercel, Render, Railway, Fly.io) | No one wants to run a server | Cost at scale; where migrations run; the API address when web and API are hosted apart |
| Container service (Cloud Run, ECS) | Load varies, or one server is not enough | No lasting local disk; each instance has its own connection pool |
| Serverless functions | Rare, short, bursty work | Cold starts, time limits, database connections |
| Kubernetes | Many services and a team that already runs it | The cluster is a system to operate by itself |

## Releasing without a pause

| Strategy | How | Needs |
|---|---|---|
| Recreate (default) | Replace the container | Accepts a few seconds down |
| Rolling | Replace instances one by one | Two or more instances; old and new code run together |
| Blue-green | Start a second full copy, then switch the proxy | Double resources; one database that both versions accept |
| Canary | Send a small share of traffic first | Enough traffic and metrics to see a difference |

Compose on one server does recreate. Do not script the others by hand; pick a platform that provides them.
