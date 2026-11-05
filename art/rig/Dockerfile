# Godot 4.7.2 có renderer thật (OpenGL phần mềm qua Mesa + Xvfb) để render rig Skeleton2D ra PNG.
# Build:  docker build -t hero-rig-render art/rig
# Chạy :  docker run --rm -v "$PWD/art/rig/godot:/proj" hero-rig-render <script.gd> [args]
FROM debian:bookworm-slim
ARG GODOT_VERSION=4.7.2
ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl unzip \
      xvfb xauth libgl1 libgl1-mesa-dri libegl1 libxcursor1 libxinerama1 libxrandr2 libxi6 libxext6 \
      libfontconfig1 libxkbcommon0 libasound2 libpulse0 libdbus-1-3 \
    && rm -rf /var/lib/apt/lists/*
RUN set -e; case "$TARGETARCH" in arm64) A=arm64;; *) A=x86_64;; esac; \
    curl -fsSL -o /tmp/g.zip "https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable/Godot_v${GODOT_VERSION}-stable_linux.$A.zip"; \
    unzip -q /tmp/g.zip -d /tmp; mv "/tmp/Godot_v${GODOT_VERSION}-stable_linux.$A" /usr/local/bin/godot; rm /tmp/g.zip
ENV LIBGL_ALWAYS_SOFTWARE=1
WORKDIR /proj
ENTRYPOINT ["sh", "-c", "godot --headless --path /proj --import >/dev/null 2>&1; exec xvfb-run -a -s '-screen 0 1280x1024x24' godot --path /proj --rendering-driver opengl3 --audio-driver Dummy --script \"$0\" -- \"$@\""]
