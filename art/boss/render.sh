#!/bin/sh
# Render frame boss từ .tscn bằng Godot 4.7.2 trong Docker (image hero-rig-render), project riêng art/boss/godot
# (viewport 1024 = ô 256 ×4). Dùng: sh art/boss/render.sh <code>  -> art/boss/godot/frames/<code>_<dir>/<anim>_<f>.png
set -e
G="$(cd "$(dirname "$0")/godot" && pwd)"
cd "$G"
rm -rf "frames/$1_down" "frames/$1_up" "frames/$1_side"
docker run --rm -v "$PWD:/proj" --entrypoint sh hero-rig-render -c "
  godot --headless --path /proj --import > /proj/render_log_$1.txt 2>&1;
  xvfb-run -a -s '-screen 0 1280x1024x24' godot --path /proj --rendering-driver opengl3 --audio-driver Dummy \
    --script render.gd -- manifest_$1.json res://frames >> /proj/render_log_$1.txt 2>&1"
grep -E "ERROR|SCRIPT ERROR" render_log_$1.txt | grep -v -i alsa | head -5 || true
grep -E " x[0-9]+$" render_log_$1.txt | wc -l | xargs echo "animation đã render:"
