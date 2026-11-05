#!/bin/sh
# NPC (chỉ hướng down): dựng rig + render Python + ghép sheet. Dùng: sh art/rig/run_npc.sh <code> <out_dir> [godot]
#   thêm "godot" để render bằng Godot trong Docker (bản giao), mặc định render Python (xem nhanh).
set -e
cd "$(dirname "$0")/.."
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
$R rig/rig_build.py rig/specs/$1.py > /dev/null
if [ "$3" = "godot" ]; then
  sh rig/render.sh $1 > /dev/null; F=rig/godot/frames
else
  $R rig/preview_py.py $1_down rig/godot/frames_py; F=rig/godot/frames_py
fi
$R rig/assemble.py $1 $F $2
