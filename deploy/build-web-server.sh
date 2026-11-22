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
export GODOT_SILENCE_ROOT_WARNING=1
# Build từ BẢN SAO .build/client: tools/trim_sheets.gd ghi đè ảnh sheet (cắt viền trong suốt → ảnh GPU nhỏ ~8 lần, điện
# thoại khỏi hết bộ nhớ) — làm thẳng trên client/ thì sửa file trong git, lần git pull sau bị xung đột.
# Giữ .godot của bản sao giữa các lần build (chỉ import lại ảnh đổi); lần đầu mồi bằng .godot của client/.
SRC="$ROOT/client"
BUILD="$ROOT/.build/client"
mkdir -p "$BUILD"
if [ ! -d "$BUILD/.godot" ] && [ -d "$SRC/.godot" ]; then cp -a "$SRC/.godot" "$BUILD/"; fi
find "$BUILD" -mindepth 1 -maxdepth 1 ! -name .godot -exec rm -rf {} +
(cd "$SRC" && tar cf - --exclude=./.godot --exclude=./build .) | (cd "$BUILD" && tar xf -)
cd "$BUILD"
"$GODOT" --headless --path "$BUILD" --script res://tools/trim_sheets.gd
# Ảnh nhân vật / quái / NPC / nhà cửa / hiệu ứng / chân dung, tranh Sử Ký, nhạc nền: tách khỏi index.pck ra thư mục a/
# (client tải khi cần — client/scripts/assets.gd). Cache theo nội dung ở .build/asset-cache: chỉ mã hoá ảnh đổi.
# TQ_REMOTE_ASSETS=0 bash deploy/build-web-server.sh → build kiểu cũ (mọi thứ trong pck).
ASTAGE="$ROOT/.build/web-a"
rm -rf "$ASTAGE"
if [ "${TQ_REMOTE_ASSETS:-1}" != "0" ]; then
  "$GODOT" --headless --path "$BUILD" --script res://tools/export_assets.gd -- "$ASTAGE" "$ROOT/.build/asset-cache"
  test -f "$BUILD/assets/remote.json"
fi
"$GODOT" --headless --import >/dev/null 2>&1 || true
NEW="$ROOT/deploy/out/web.new"
rm -rf "$NEW" && mkdir -p "$NEW"
"$GODOT" --headless --export-release "Web" "$NEW/index.html"
test -f "$NEW/index.wasm"
if [ -d "$ASTAGE" ]; then
  mv "$ASTAGE" "$NEW/a"
  # giữ thêm file của bản đang chạy: người chơi chưa tải lại trang (còn bản cũ) vẫn tải được ảnh của bản đó.
  # Chỉ lấy theo list.txt của bản trước (= 1 đời) nên thư mục không phình mãi.
  OLD_A="$ROOT/deploy/out/web/a"
  if [ -f "$OLD_A/list.txt" ]; then
    while IFS= read -r f; do
      [ -n "$f" ] && [ -f "$OLD_A/$f" ] && [ ! -e "$NEW/a/$f" ] && { ln "$OLD_A/$f" "$NEW/a/$f" 2>/dev/null || cp "$OLD_A/$f" "$NEW/a/$f"; }
    done < "$OLD_A/list.txt"
  fi
  # service worker: cất file a/ vào Cache Storage, dọn file cũ (deploy/web/tq-sw-assets.js)
  cat "$ROOT/deploy/web/tq-sw-assets.js" >> "$NEW/index.service.worker.js"
fi
cp "$ROOT/deploy/web/tq-log.js" "$NEW/tq-log.js"  # nhật ký lỗi (index.html nạp trước Godot — export_presets head_include)
cp "$ROOT/server/src/admin.html" "$NEW/admin.html"  # trang admin (chỉ chạy khi server bật ADMIN_TOKEN ≥ 32 ký tự)
# đổi thư mục một lần để người đang tải trang không nhận file dở dang
rm -rf "$ROOT/deploy/out/web.old"
[ -d "$ROOT/deploy/out/web" ] && mv "$ROOT/deploy/out/web" "$ROOT/deploy/out/web.old"
mv "$NEW" "$ROOT/deploy/out/web"
rm -rf "$ROOT/deploy/out/web.old"
echo "Xong: $ROOT/deploy/out/web ($(du -sh "$ROOT/deploy/out/web" | cut -f1))"
