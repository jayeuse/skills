#!/usr/bin/env bash
# Usage: bash deploy.sh <commit-sha>
# Back up, migrate, release, check health. Returns to the old images if unhealthy.
set -euo pipefail
cd "$(dirname "$0")"

new=${1:?usage: bash deploy.sh <commit-sha>}
grep -q '^IMAGE_TAG=' .env || { echo ".env needs an IMAGE_TAG= line" >&2; exit 1; }
old=$(sed -n 's/^IMAGE_TAG=//p' .env)
export IMAGE_TAG=$new

docker compose pull --policy missing api web # skipped for images you loaded by hand
docker compose up -d --wait db
bash backup.sh
docker compose run --rm migrate

if docker compose up -d --no-build --remove-orphans --wait --wait-timeout 90; then
  docker compose exec -T caddy sh -c 'caddy reload --config /etc/caddy/$CADDY_CONFIG --adapter caddyfile'
  sed -i "s|^IMAGE_TAG=.*|IMAGE_TAG=$new|" .env
  echo "$(date -u +%FT%TZ) $new released" >> releases.log
  echo "Released $new."
  exit 0
fi

echo "$(date -u +%FT%TZ) $new FAILED" >> releases.log
echo "Release $new is unhealthy." >&2
docker compose logs --tail=50 api web >&2
if [ -n "$old" ]; then
  IMAGE_TAG=$old docker compose up -d --no-build --wait --wait-timeout 90
  echo "Returned to $old. The database keeps the new migrations." >&2
fi
exit 1
