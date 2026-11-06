#!/bin/sh
# Dựng + render TUẦN TỰ mọi biến thể P5/P6 (cung_nam, cung_nu). Godot quá 5 phút = treo -> dùng render Python.
# Dùng: sh gear/P56/cung/tools/build_all.sh [code ...]   (chạy từ art/)
cd "$(dirname "$0")/../../../.."
export RIG_GODOT=$PWD/gear/P56/cung/godot RIG_SPECS=gear/P56/cung/specs
W=gear/P56/cung/work
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
CODES="$*"
[ -z "$CODES" ] && for h in cung_nam cung_nu; do for t in p5 p6; do for v in "" full hair bow maska maskb maskonly; do CODES="$CODES hero_${h}_${t}${v}"; done; done; done
for c in $CODES; do
  mkdir -p $W/py/$c $W/godot/$c
  sh rig/run_py.sh $c $W/py/$c > $W/py/$c/build.log 2>&1 || { echo "$c: LỖI build"; tail -3 $W/py/$c/build.log; continue; }
  sh rig/render.sh $c > $W/godot/$c/render.log 2>&1 &
  pid=$!; n=0
  while kill -0 $pid 2>/dev/null && [ $n -lt 300 ]; do sleep 5; n=$((n + 5)); done
  if kill -0 $pid 2>/dev/null; then
    echo "$c: Godot TREO (>5 phút) -> dùng render Python"
    $R rig/assemble.py $c $RIG_GODOT/frames_py $W/godot/$c --spec $RIG_SPECS/$c.py | tail -1
    echo python > $W/godot/$c/SOURCE
  else
    $R rig/assemble.py $c $RIG_GODOT/frames $W/godot/$c --spec $RIG_SPECS/$c.py | tail -1
    echo "$c: Godot ${n}s"
    echo godot > $W/godot/$c/SOURCE
  fi
done
