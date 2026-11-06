#!/bin/sh
# b.sh <code> : dựng rig (tools/rig_build.py bản nhánh) + render Python (BẢN GIAO) + ghép sheet vào sprites/
cd "$(dirname "$0")/../../.."
C=$1
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
export RIG_GODOT=$PWD/gd2/quai_v5b/godot
Q=gd2/quai_v5b
$R $Q/tools/rig_build.py $Q/specs/$C.py || exit 1
for d in down up side; do [ -f $RIG_GODOT/rigdata_${C}_$d.json ] && $R rig/preview_py.py ${C}_$d $RIG_GODOT/frames_py; done
$R rig/assemble.py $C $RIG_GODOT/frames_py $Q/sprites --spec $Q/specs/$C.py --cell 128
