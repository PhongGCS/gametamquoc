#!/usr/bin/env bash
# Sinh client/scripts/build_info.gd (commit + giờ build) — màn đăng nhập hiện "Phiên bản …". File này không vào git.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REV=$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo dev)
printf 'extends RefCounted\nconst REV := "%s"\nconst DATE := "%s"\n' "$REV" "$(TZ=Asia/Ho_Chi_Minh date '+%d/%m %H:%M')" > "$ROOT/client/scripts/build_info.gd"
echo "Phiên bản client: $REV"
