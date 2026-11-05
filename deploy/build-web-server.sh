#!/usr/bin/env bash
# Build bản Web NGAY TRÊN VPS (không cần Docker): tải Godot headless + template Web một lần vào .tools/,
# export client ra deploy/out/web/ (nginx phục vụ thẳng thư mục này).
#   bash deploy/build-web-server.sh
set -euo pipefail
GODOT_VERSION=4.7.2
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/.tools"
case "$(uname -m)" in aarch64|arm64) A=arm64;; *) A=x86_64;; esac
GODOT="$TOOLS/godot-$GODOT_VERSION-$A"
TPL_DIR="$HOME/.local/share/godot/export_templates/$GODOT_VERSION.stable"
mkdir -p "$TOOLS" "$TPL_DIR"

if [ ! -x "$GODOT" ]; then
  echo "Tải Godot $GODOT_VERSION ($A)..."
  curl -fsSL -o "$TOOLS/g.zip" "https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable/Godot_v${GODOT_VERSION}-stable_linux.$A.zip"
  unzip -qo "$TOOLS/g.zip" -d "$TOOLS"
  mv "$TOOLS/Godot_v${GODOT_VERSION}-stable_linux.$A" "$GODOT"
  rm -f "$TOOLS/g.zip"
  chmod +x "$GODOT"
fi
if [ ! -f "$TPL_DIR/web_nothreads_release.zip" ]; then
  echo "Tải template Web (~10MB)..."
  python3 "$ROOT/docker/fetch_template.py" \
    "https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable/Godot_v${GODOT_VERSION}-stable_export_templates.tpz" \
    templates/web_nothreads_release.zip "$TPL_DIR/web_nothreads_release.zip"
  echo "$GODOT_VERSION.stable" > "$TPL_DIR/version.txt"
fi
# Godot kiểm tra cả template debug dù chỉ export bản release → dùng chung file release cho đủ điều kiện
[ -f "$TPL_DIR/web_nothreads_debug.zip" ] || cp "$TPL_DIR/web_nothreads_release.zip" "$TPL_DIR/web_nothreads_debug.zip"

bash "$ROOT/deploy/gen-version.sh"
cd "$ROOT/client"
export GODOT_SILENCE_ROOT_WARNING=1
"$GODOT" --headless --import >/dev/null 2>&1 || true
NEW="$ROOT/deploy/out/web.new"
rm -rf "$NEW" && mkdir -p "$NEW"
"$GODOT" --headless --export-release "Web" "$NEW/index.html"
test -f "$NEW/index.wasm"
cp "$ROOT/server/src/admin.html" "$NEW/admin.html"  # trang admin (chỉ chạy khi server bật ADMIN_TOKEN ≥ 32 ký tự)
# đổi thư mục một lần để người đang tải trang không nhận file dở dang
rm -rf "$ROOT/deploy/out/web.old"
[ -d "$ROOT/deploy/out/web" ] && mv "$ROOT/deploy/out/web" "$ROOT/deploy/out/web.old"
mv "$NEW" "$ROOT/deploy/out/web"
rm -rf "$ROOT/deploy/out/web.old"
echo "Xong: $ROOT/deploy/out/web ($(du -sh "$ROOT/deploy/out/web" | cut -f1))"
