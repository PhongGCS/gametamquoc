#!/bin/sh
# Boss: dựng rig + render Python (xem nhanh) hoặc Godot (bản giao) + ghép sheet ô 256.
#   sh art/boss/run_py.sh [godot]
set -e
cd "$(dirname "$0")/.."
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
C=boss_trinh_vien_chi
$R boss/tools/rig_build.py boss/specs/$C.py
if [ "$1" = "godot" ]; then
  sh boss/render.sh $C; F=boss/godot/frames; O=boss/sprites
else
  for d in down up side; do $R boss/tools/preview_py.py ${C}_$d boss/godot/frames_py; done
  F=boss/godot/frames_py; O=boss/work/sheet_py
fi
$R boss/tools/assemble.py $C $F $O --spec boss/specs/$C.py --cell 256
