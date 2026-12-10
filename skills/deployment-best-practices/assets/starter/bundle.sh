#!/usr/bin/env bash
# Usage: IMAGE_REPO=ghcr.io/owner/repo bash bundle.sh <commit-sha>
# One file for a server with no internet. Run at that commit, on a connected machine.
set -euo pipefail
cd "$(dirname "$0")"

tag=${1:?usage: bash bundle.sh <commit-sha>}
repo=${IMAGE_REPO:?set IMAGE_REPO, for example ghcr.io/owner/repo}
name="release-$tag"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir "$stage/$name"

images=("$repo/api:$tag" "$repo/web:$tag" caddy:2 postgres:18)
for image in "${images[@]}"; do docker pull "$image"; done
docker save -o "$stage/$name/images.tar" "${images[@]}"
cp -r compose.yaml compose.office.yaml certs.sh caddy deploy.sh backup.sh restore-test.sh support.sh .env.example "$stage/$name/"
(cd "$stage/$name" && find . -type f ! -name SHA256SUMS -exec sha256sum {} + > SHA256SUMS)

tar -czf "$name.tar.gz" -C "$stage" "$name"
echo "Bundle: $name.tar.gz"
