#!/usr/bin/env bash
# Dump the database to backups/. A copy on this server alone is not a backup.
set -euo pipefail
cd "$(dirname "$0")"
umask 077
mkdir -p backups

file="backups/app-$(date -u +%Y%m%dT%H%M%SZ).dump"
docker compose exec -T db pg_dump -U app -d app -Fc > "$file.partial"
mv "$file.partial" "$file"
find backups -name 'app-*.dump' -mtime +14 -delete
echo "Backup: $file"
