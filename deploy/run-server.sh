#!/usr/bin/env bash
# Lệnh chạy cho daemon supervisor (FlashPanel). Đọc deploy/tamquoc.env nếu có (file này không đưa vào git).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PORT=7777 BIND=127.0.0.1 DATA_DIR="$ROOT/data" CHANNEL_CAP=150
if [ -f "$ROOT/deploy/tamquoc.env" ]; then set -a; . "$ROOT/deploy/tamquoc.env"; set +a; fi
mkdir -p "$DATA_DIR"
exec "$ROOT/server/target/release/tamquoc-server"
