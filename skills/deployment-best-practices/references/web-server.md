# Web server and HTTPS

For every strategy. One web server takes all traffic on 80 and 443 and passes it to the apps.

## Choose

| Server | Use when | Files |
|---|---|---|
| **Caddy** (default) | Nothing forces another. It gets and renews certificates itself | `assets/starter/caddy/`, `assets/native/Caddyfile` |
| nginx | The client's IT requires it, or it already serves this machine. You own certificates and renewal | `assets/nginx/app.conf` |
| Platform or load balancer | A cloud service ends HTTPS in front of you | Its documentation; the rules below still apply |
| IIS | Not covered. It needs URL Rewrite and Application Request Routing. Say so before you promise it | |

Never run two web servers for the same ports. If one already owns 80 and 443, add a site to it, or agree to replace it.

   Wrong: start Caddy on a server whose nginx already serves other sites on 443
   Correct: add an nginx site for the app, and leave the other sites alone

## What any web server must do

1. End HTTPS, and redirect plain HTTP to it.
2. Send `/api/*` and `/health` to the API and everything else to the web app. One origin, so no CORS.
3. Be the only reachable part. Apps listen inside the Compose network or on `127.0.0.1`.
4. Pass `Host`, `X-Forwarded-Proto`, and `X-Forwarded-For`. When it is the first server the user reaches, **overwrite** `X-Forwarded-For`; a value from the client can be forged.
5. Limit the request body (10 MB in the starter). Raise it on purpose for upload routes.
6. Send `Strict-Transport-Security` and `X-Content-Type-Options`. Content Security Policy per the React skill.
7. Do not buffer **or compress** server-sent events, and upgrade WebSockets. Caddy handles WebSockets itself; for an event stream, keep that path out of `encode` and set `flush_interval -1`.
8. Close idle upstream connections before the app does (Uvicorn: 5 s), or requests fail with 502 now and then.
9. Add no CORS headers at the proxy. One origin needs none.

`Strict-Transport-Security` makes browsers refuse plain HTTP and certificate errors for that name for a year. Send it only when HTTPS works and will keep working. Do not add `includeSubDomains` or `preload` without the domain owner's decision.

## Certificates by situation

| Situation | How | Your work |
|---|---|---|
| Developer machine | `http://localhost` | None |
| Public domain | Automatic (Let's Encrypt) | DNS points to the server; 80 and 443 open from the internet |
| Internal name | Your own authority (`certs.sh`), or Caddy's for a pilot | A DNS record, and trust set up on every device |
| The organization issues certificates | Their files | Install, and track the expiry date |
| Real domain, server not public | DNS challenge | Access to the DNS account; Caddy needs a provider module built in (not in the starter) |

Ask which applies before you write configuration. For an office, ask for their certificate first.

## The name

1. Users type a name, not an IP address. The application and certificate are tied to it.
2. For a private network, prefer a DNS record such as `app.company.internal`. A `.local` name works only if something on the network answers for it, and not across subnets.
3. Do not invent a public-looking domain you do not own.

## Private names without the organization's certificate

Someone must issue certificates, and every device must trust that issuer.

| Method | Use for | Cost |
|---|---|---|
| `assets/starter/certs.sh` and `Caddyfile.office` | A client site, or any device that is not yours | You run one script and keep its authority backed up |
| Caddy's own authority (`tls internal`, automatic for `.internal`, `.local`, `.home.arpa`) | A pilot with your own devices | Its root can sign **any** website for a device that trusts it |

   Wrong: install Caddy's unrestricted root on a client's phones
   Correct: an authority limited to the one name, whose root key no longer exists

With `certs.sh`:

1. Set `SITE_ADDRESS` to the name, run `bash certs.sh <name>`, add `COMPOSE_FILE` and `CADDY_CONFIG` to `.env` (see `.env.example`), then deploy.
2. The script makes a root, signs one issuer restricted to that name, and discards the root key. It never replaces an existing authority.
3. Port 80 serves only `/trust/`: the security code, the certificate, an Apple profile, and steps for each system. Everything else redirects to HTTPS.
4. Give users the **security code by another route** (on paper, or shown on the server). The page travels over plain HTTP, so the code is what proves the certificate is yours.
5. Run it daily from cron. It renews the 397-day certificate 30 days early and restarts Caddy; devices need nothing new.
6. Back up `certs/ca` with the secrets. Losing it means setting up every device again. Never serve or mount that folder.
7. The name is fixed in the authority. A new name means a new authority and new setup on every device, so agree on the name first.
8. With managed devices, push `certs/trust/ca.crt` through device management instead of the page.

## Certificate files from the organization

1. Put the full chain and the key in `caddy/` on the server. Git ignores them; never commit or send a private key.
2. Add `tls /etc/caddy/cert.pem /etc/caddy/key.pem` inside the site block.
3. Record the expiry date, who renews, and an alert two weeks before.

## Caddy

1. `SITE_ADDRESS` in `.env` is the name. A bare name means HTTPS; `http://` means none.
2. Mount the folder that holds the `Caddyfile`, not the single file, or a reload may not see a new version.
3. Keep `/data` in a persistent volume. It holds certificates and keys.
4. Check, then reload: `docker compose exec caddy caddy validate --config /etc/caddy/Caddyfile`, then `caddy reload` with the same `--config`.
5. A reload with an unchanged `Caddyfile` does not read replaced certificate files; restart Caddy.
6. While testing public certificates, use the staging authority (`acme_ca https://acme-staging-v02.api.letsencrypt.org/directory`) to avoid rate limits.

## nginx

Start from `assets/nginx/app.conf`. In Compose, point the upstreams at `api:8000` and `web:3000`.

1. The HTTPS block cannot start before its certificate exists. Enable the port 80 block first.
2. Public certificate: `certbot certonly --webroot -w /var/www/certbot -d <name> --deploy-hook "systemctl reload nginx"`, then prove renewal with `certbot renew --dry-run`.
3. Always `nginx -t` before `systemctl reload nginx`.
4. For server-sent events add `proxy_buffering off;` on that location. For WebSockets add the `Upgrade` and `Connection` headers.

   Wrong: `proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;` on the first server (keeps the client's forged value)
   Correct: `proxy_set_header X-Forwarded-For $remote_addr;`

## Verify

From a user's machine, never only from the server:

```bash
curl -sI http://<name>/                 # redirects to https
curl -sS https://<name>/health          # no -k
openssl s_client -connect <name>:443 -servername <name> </dev/null 2>/dev/null | openssl x509 -noout -issuer -dates
```

`curl -k` or clicking past a warning proves nothing.

## Symptoms

| Symptom | Check |
|---|---|
| No public certificate | DNS, ports 80 and 443 from outside, rate limit, web server log |
| Warning on some devices only | The authority is not installed there |
| Warning on all devices | Wrong name, expired certificate, or missing intermediate |
| 502 | The app is down or the upstream address is wrong |
| 413 | The body limit |
| Redirect loop | A second proxy in front, and the app does not receive `X-Forwarded-Proto` |
