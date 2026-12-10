# Logs, monitoring, and alerts

## Logs

1. Write to standard output as structured lines with a request ID. Docker or journald keeps them.
2. Follow them with `docker compose logs -f api` (native: `journalctl -u app-api -f`). Find one case by the request ID the user reports.
3. Log an error once, with context. Never log secrets, tokens, or whole request bodies.
4. Decide how long logs are kept. Rotation limits size, not age.

## Watch these first

| Watch | How | Alert when |
|---|---|---|
| Site up | A check on `/health` **from outside the server**, every 1 to 5 minutes | 2 failures in a row |
| Errors | An error tracking service, or a daily look at error logs | A new error type, or a clear rise |
| Disk | `df -h /` and `docker system df` on a schedule | Above 80% |
| Backups | Age of the newest copy at its **off-server** location | Older than one day |
| Certificate | The uptime service's expiry check | Under 14 days |
| Restart loops | `docker compose ps` | Any |

At an isolated on-premise site, run the check on another machine on their network and notify a named person. A script on the same server cannot report that the server is off.

## Alerts

1. Alert on what users feel. High CPU alone is not an alert.
2. Two levels: act now, or look this week.
3. Each alert has a note: what it means and the first command.
4. Fire each alert once on purpose.
5. Fix or delete alerts that people ignore.

   Wrong: page on CPU above 80% while a broken sign-in stays silent
   Correct: alert on a failed `/health` and on rising errors

## When to add more

Add metrics, dashboards, or tracing only for a question these cannot answer, such as "which route became slow last week". Then record rate, errors, and duration percentiles per route. Never use user IDs or raw URLs as metric labels.

## Capacity signals

| Signal | Means |
|---|---|
| Exit code 137, memory near the limit | Out of memory |
| "too many connections", or slow requests with low CPU | Workers times pool size exceeds the database limit |
| Disk grows with every release | Old images, or unbounded logs, tables, or uploads |
