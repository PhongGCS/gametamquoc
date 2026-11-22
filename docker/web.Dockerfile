# Export client Godot ra bản Web rồi phục vụ bằng nginx.
# Build context: thư mục server-hero-tam-quoc/
FROM debian:bookworm-slim AS export
ARG GODOT_VERSION=4.7.2
ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl unzip fontconfig \
    && rm -rf /var/lib/apt/lists/*
# Godot editor (headless) đúng kiến trúc máy build
RUN set -e; case "$TARGETARCH" in arm64) A=arm64;; *) A=x86_64;; esac; \
    curl -fsSL -o /tmp/g.zip "https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable/Godot_v${GODOT_VERSION}-stable_linux.$A.zip"; \
    unzip -q /tmp/g.zip -d /tmp; mv "/tmp/Godot_v${GODOT_VERSION}-stable_linux.$A" /usr/local/bin/godot; rm /tmp/g.zip
# Template Web (bản không thread → không cần header COOP/COEP).
# Lấy sẵn bằng: python3 docker/fetch_template.py <url .tpz> templates/web_nothreads_release.zip docker/cache/web_nothreads_release.zip
# (chỉ tải ~10MB bằng HTTP Range thay vì cả gói ~1GB)
COPY docker/cache/web_nothreads_release.zip /root/.local/share/godot/export_templates/${GODOT_VERSION}.stable/web_nothreads_release.zip
RUN echo "${GODOT_VERSION}.stable" > /root/.local/share/godot/export_templates/${GODOT_VERSION}.stable/version.txt
WORKDIR /src
COPY client/ .
# cắt viền trong suốt các sheet nhân vật / quái / NPC (ảnh GPU nhỏ ~8 lần, điện thoại khỏi hết bộ nhớ) — trên bản sao trong image
RUN godot --headless --path /src --script res://tools/trim_sheets.gd
# ảnh / nhạc lớn tách khỏi index.pck ra build/web/a/ (client tải khi cần — scripts/assets.gd, tools/export_assets.gd)
ARG TQ_REMOTE_ASSETS=1
RUN if [ "$TQ_REMOTE_ASSETS" != "0" ]; then \
      godot --headless --path /src --script res://tools/export_assets.gd -- /web-a /tmp/asset-cache \
      && test -f /src/assets/remote.json; fi
RUN godot --headless --import >/dev/null 2>&1 || true; \
    mkdir -p build/web && godot --headless --export-release "Web" build/web/index.html \
    && ls -la build/web && test -f build/web/index.wasm
# nhật ký lỗi (index.html nạp trước Godot — export_presets head_include)
COPY deploy/web/tq-log.js build/web/tq-log.js
# service worker: cất file a/ vào Cache Storage, dọn file cũ
COPY deploy/web/tq-sw-assets.js /tmp/tq-sw-assets.js
RUN if [ -d /web-a ]; then mv /web-a build/web/a && cat /tmp/tq-sw-assets.js >> build/web/index.service.worker.js; fi

FROM nginx:1.27-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=export /src/build/web /usr/share/nginx/html
COPY server/src/admin.html /usr/share/nginx/html/admin.html
