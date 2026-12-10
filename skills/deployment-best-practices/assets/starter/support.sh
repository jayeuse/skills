#!/usr/bin/env bash
# Usage: bash support.sh
# Facts for a support request. Leaves out .env and the resolved Compose config.
# Logs may contain personal data: read the file before you send it.
set -euo pipefail
cd "$(dirname "$0")"
umask 077
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

collect() { name=$1 && shift && { "$@" > "$stage/$name.txt" 2>&1 || true; }; }

collect date date -u
collect version grep '^IMAGE_TAG=' .env
collect releases tail -n 20 releases.log
collect containers docker compose ps --all
collect docker docker version
collect migration docker compose run --rm migrate alembic current
collect disk df -h
collect docker-disk docker system df
collect memory free -h
collect logs docker compose logs --no-color --timestamps --tail=500

file="support-$(date -u +%Y%m%dT%H%M%SZ).tar.gz"
tar -czf "$file" -C "$stage" .
echo "Support file: $file"
