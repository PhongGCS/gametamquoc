#!/bin/sh
# make.sh <code> [cell] : dựng rig + render Python (đối chiếu) + render Godot (khoá) + assemble + check
cd "$(dirname "$0")/../../.."
C=$1; CELL=${2:-128}
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
export RIG_GODOT=$PWD/gd2/quai_v3b/godot
Q=gd2/quai_v3b
$R gd2/quai_v3b/tools/rig_build.py $Q/specs/$C.py || exit 1
for d in down up side; do [ -f $RIG_GODOT/rigdata_${C}_$d.json ] && $R rig/preview_py.py ${C}_$d $RIG_GODOT/frames_py; done
sh gd2/tools/render_locked.sh $C || { echo "GODOT LỖI/khoá"; exit 9; }
$R rig/assemble.py $C $RIG_GODOT/frames $Q/sprites --spec $Q/specs/$C.py --cell $CELL
