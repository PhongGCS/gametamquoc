#!/bin/sh
# Dựng + render Godot + ghép sheet cho mọi biến thể giáp P1 muu_nam (chạy từ art/).
set -e
B=gear/P2/muu/nam
export RIG_GODOT=$PWD/$B/godot RIG_SPECS=$B/specs
R() { uv run -q --python 3.12 --with pillow --with numpy --with scipy python "$@"; }
for v in "" full hair fan maska maskb maskhi; do
  c=hero_muu_nam_p2$v
  mkdir -p $B/work/py/$c $B/work/godot/$c
  echo "== $c"
  sh rig/run_py.sh $c $B/work/py/$c 2>&1 | tail -1
  sh rig/render.sh $c
  R rig/assemble.py $c $RIG_GODOT/frames $B/work/godot/$c --spec $B/specs/$c.py | tail -1
done
