#!/usr/bin/env bash
# Chạy trên VPS (cần cargo/rustup như pagoda-server), từ thư mục chứa mã nguồn server/ đã upload:
#   sudo bash deploy/install-server.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/server"
# rusqlite (feature "bundled") biên dịch SQLite bằng C → cần cc (Ubuntu/Debian: apt install build-essential)
if ! command -v cc >/dev/null 2>&1; then
  echo "Thiếu trình biên dịch C (cc). Cài: sudo apt install -y build-essential" >&2
  exit 1
fi
cargo build --release --bin tamquoc-server
install -d /opt/tamquoc /opt/tamquoc/data /opt/tamquoc/web /etc/tamquoc
install -m 755 target/release/tamquoc-server /opt/tamquoc/tamquoc-server
if [ ! -f /etc/tamquoc/tamquoc.env ]; then
  install -m 600 "$ROOT/deploy/tamquoc.env.example" /etc/tamquoc/tamquoc.env
fi
install -m 644 "$ROOT/deploy/tamquoc.service" /etc/systemd/system/tamquoc.service
systemctl daemon-reload
systemctl enable tamquoc
systemctl restart tamquoc
sleep 1
systemctl --no-pager status tamquoc | head -5
