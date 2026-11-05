#!/usr/bin/env bash
# Lệnh chạy cho daemon supervisor (FlashPanel). Đọc deploy/tamquoc.env nếu có (file này không đưa vào git).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PORT=7777 BIND=127.0.0.1 DATA_DIR="$ROOT/data" CHANNEL_CAP=150
if [ -f "$ROOT/deploy/tamquoc.env" ]; then set -a; . "$ROOT/deploy/tamquoc.env"; set +a; fi
# Trang admin ở production: CHỈ bật khi deploy/tamquoc.env (không vào git) có ADMIN_TOKEN ≥ 32 ký tự, khác key dev
# đã commit trong docker-compose.yml. Trang: …/anh-hung-tam-quoc/admin.html (lệnh đi qua WebSocket game, không cần nginx).
unset ADMIN_BIND ADMIN_PORT
if [ -n "${ADMIN_TOKEN:-}" ]; then
  DEV_TOKEN=$(grep -o 'ADMIN_TOKEN:-[^}]*' "$ROOT/docker-compose.yml" 2>/dev/null | cut -d- -f2- || true)
  if [ "${#ADMIN_TOKEN}" -lt 32 ] || [ "$ADMIN_TOKEN" = "$DEV_TOKEN" ]; then
    echo "[run-server] ADMIN_TOKEN bỏ qua: cần key riêng cho production, ≥ 32 ký tự (không dùng key dev)" >&2
    unset ADMIN_TOKEN
  fi
fi
mkdir -p "$DATA_DIR"
exec "$ROOT/server/target/release/tamquoc-server"
