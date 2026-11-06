#!/bin/sh
# Boss GĐ2: dựng rig + render Python (xem nhanh) hoặc Godot có khoá (bản giao) + ghép sheet ô 256.
#   sh art/gd2/lubo_fix/run.sh <code> [godot]
set -e
cd "$(dirname "$0")/../.."
export RIG_GODOT="$PWD/gd2/lubo_fix/godot"
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
C=$1
$R gd2/lubo_fix/tools/rig_build.py gd2/lubo_fix/specs/$C.py
if [ "$2" = "godot" ]; then
  sh gd2/tools/render_locked.sh $C; F=gd2/lubo_fix/godot/frames; O=gd2/lubo_fix/sprites
else
  for d in down up side; do $R gd2/lubo_fix/tools/preview_py.py ${C}_$d gd2/lubo_fix/godot/frames_py; done
  F=gd2/lubo_fix/godot/frames_py; O=gd2/lubo_fix/work/sheet_py
fi
$R gd2/lubo_fix/tools/assemble.py $C $F $O --spec gd2/lubo_fix/specs/$C.py --cell 256
