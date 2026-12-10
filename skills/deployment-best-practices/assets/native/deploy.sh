#!/usr/bin/env bash
# Usage: sudo bash deploy.sh <commit-sha>
# Build beside the running release, back up, migrate, switch, check health.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=${APP_ROOT:-/srv/app}
env_file=${APP_ENV:-/etc/app/api.env}

new=${1:?usage: sudo bash deploy.sh <commit-sha>}
[[ $new =~ ^[0-9a-f]{40}$ ]] || { echo "Give the full 40-character commit SHA." >&2; exit 1; }
release=$root/releases/$new
old=
[ -L "$root/current" ] && old=$(readlink -f "$root/current")
[ "$release" != "$old" ] || { echo "$new is already running."; exit 0; }

as_app() { runuser -u app -- env HOME="$root" "$@"; }

rm -rf "$release" # a half-built earlier attempt
as_app mkdir -p "$release"
as_app git -C "$root/repo" fetch --quiet
as_app git -C "$root/repo" archive "$new" | as_app tar -x -C "$release"

cd "$release/api"
as_app uv sync --locked --no-dev --no-install-project
cd "$release/web"
as_app npm ci
as_app mkdir -p public
as_app npm run build
as_app cp -r public .next/standalone/
as_app cp -r .next/static .next/standalone/.next/

bash "$here/backup.sh"
(
  set -a && . "$env_file" && set +a
  cd "$release/api" && as_app .venv/bin/alembic upgrade head
)

switch_to() {
  ln -sfn "$1" "$root/current.next"
  mv -T "$root/current.next" "$root/current" # atomic
  systemctl restart app-api app-web
}

healthy() {
  for _ in $(seq 30); do
    curl -fsS -o /dev/null http://127.0.0.1:8000/health &&
      curl -fsSL -o /dev/null http://127.0.0.1:3000/ && return 0
    sleep 1
  done
  return 1
}

switch_to "$release"
if healthy; then
  echo "$(date -u +%FT%TZ) $new released" >> "$root/releases.log"
  echo "Released $new."
  exit 0
fi

echo "$(date -u +%FT%TZ) $new FAILED" >> "$root/releases.log"
echo "Release $new is unhealthy." >&2
journalctl -u app-api -u app-web -n 50 --no-pager >&2
if [ -n "$old" ]; then
  switch_to "$old"
  healthy || echo "The old release is unhealthy too." >&2
  echo "Returned to $old. The database keeps the new migrations." >&2
fi
exit 1
