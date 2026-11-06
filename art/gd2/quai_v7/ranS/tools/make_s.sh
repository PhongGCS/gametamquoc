#!/bin/sh
# make_s.sh <code> : rig_build_s + render Python (đối chiếu) + render Godot (khoá) + assemble -> ranS/sprites
B="$(cd "$(dirname "$0")/.." && pwd)"
cd "$B/../../.."         # art/
export RIG_GODOT="$B/godot"
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
$R "$B/tools/rig_build_s.py" "$B/specs/$1.py" > /dev/null || exit 1
for d in down up side; do $R rig/preview_py.py $1_$d $RIG_GODOT/frames_py; done
[ -n "$PYONLY" ] && { $R rig/assemble.py $1 $RIG_GODOT/frames_py $B/work/py_sheets --spec $B/specs/$1.py; exit; }
sh gd2/tools/render_locked.sh $1 || { echo "GODOT LỖI/khoá"; exit 9; }
$R rig/assemble.py $1 $RIG_GODOT/frames $B/sprites --spec $B/specs/$1.py
