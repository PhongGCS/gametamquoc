#!/usr/bin/env bash
# Chạy trên MÁY BẠN (có Docker): export client Godot ra bản Web → deploy/out/tamquoc-web.tar.gz
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
bash deploy/gen-version.sh
docker build -f docker/web.Dockerfile --target export -t tamquoc-export .
rm -rf deploy/out && mkdir -p deploy/out
cid=$(docker create tamquoc-export)
docker cp "$cid:/src/build/web" deploy/out/web
cp server/src/admin.html deploy/out/web/admin.html
docker rm "$cid" >/dev/null
tar -C deploy/out/web -czf deploy/out/tamquoc-web.tar.gz .
echo "Xong: deploy/out/tamquoc-web.tar.gz ($(du -h deploy/out/tamquoc-web.tar.gz | cut -f1))"
