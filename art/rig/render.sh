#!/bin/sh
# Render frame từ .tscn bằng Godot 4.7.2 trong Docker (Mesa llvmpipe + Xvfb).
# Dùng: sh art/rig/render.sh <code>      -> <RIG_GODOT>/frames/<code>_<dir>/<anim>_<f>.png
# RIG_GODOT (tuỳ chọn): thư mục project Godot riêng của nhánh (copy project.godot + render.gd), mặc định art/rig/godot.
set -e
G="${RIG_GODOT:-$(dirname "$0")/godot}"
cd "$G"
rm -rf "frames/$1_down" "frames/$1_up" "frames/$1_side"
docker run --rm -v "$PWD:/proj" --entrypoint sh hero-rig-render -c "
  godot --headless --path /proj --import > /proj/render_log_$1.txt 2>&1;
  xvfb-run -a -s '-screen 0 1280x1024x24' godot --path /proj --rendering-driver opengl3 --audio-driver Dummy \
    --script render.gd -- manifest_$1.json res://frames >> /proj/render_log_$1.txt 2>&1"
grep -E "ERROR|SCRIPT ERROR" render_log_$1.txt | grep -v -i alsa | head -5 || true
grep -E " x[0-9]+$" render_log_$1.txt | wc -l | xargs echo "animation đã render:"
