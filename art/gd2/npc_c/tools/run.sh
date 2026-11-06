#!/bin/sh
# NPC GĐ2 (down): dựng rig + render + ghép. Chạy từ art/: sh gd2/npc_c/tools/run.sh <code> [godot]
# Python: frames_py (xem nhanh / đối chiếu). godot: render khoá toàn cục (gd2/tools/render_locked.sh).
set -e
cd "$(dirname "$0")/../../.."
export RIG_GODOT="$PWD/gd2/npc_c/godot"
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
$R rig/rig_build.py gd2/npc_c/specs/$1.py > /dev/null
$R rig/preview_py.py $1_down $RIG_GODOT/frames_py > /dev/null
if [ "$2" = "godot" ]; then
  sh gd2/tools/render_locked.sh $1; F=$RIG_GODOT/frames
else
  F=$RIG_GODOT/frames_py
fi
$R rig/assemble.py $1 $F gd2/npc_c/sprites --spec gd2/npc_c/specs/$1.py
