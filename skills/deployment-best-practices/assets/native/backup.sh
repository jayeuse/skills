#!/usr/bin/env bash
# Usage: sudo bash backup.sh. A copy on this server alone is not a backup.
set -euo pipefail
dir=${APP_BACKUPS:-/var/backups/app}
umask 077
cd / # a folder the postgres user can enter
mkdir -p "$dir"

file="$dir/app-$(date -u +%Y%m%dT%H%M%SZ).dump"
runuser -u postgres -- pg_dump -d app -Fc > "$file.partial"
mv "$file.partial" "$file"
find "$dir" -name 'app-*.dump' -mtime +14 -delete
echo "Backup: $file"
