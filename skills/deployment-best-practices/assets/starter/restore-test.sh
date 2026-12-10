#!/usr/bin/env bash
# Usage: bash restore-test.sh backups/<file>.dump
# Restores into a scratch database, counts tables, removes it. Live data is not touched.
set -euo pipefail
file=$(realpath "${1:?usage: bash restore-test.sh <dump-file>}")
cd "$(dirname "$0")"
scratch=restore_test

db() { docker compose exec -T db "$@"; }

db dropdb -U app --if-exists "$scratch"
db createdb -U app "$scratch"
trap 'db dropdb -U app --if-exists "$scratch"' EXIT

db pg_restore -U app -d "$scratch" --exit-on-error < "$file"
tables=$(db psql -U app -d "$scratch" -tAc "select count(*) from information_schema.tables where table_schema = 'public'")
[ "$tables" -gt 0 ] || { echo "Restore produced no tables." >&2; exit 1; }
echo "Restore works: $tables tables from $file"
