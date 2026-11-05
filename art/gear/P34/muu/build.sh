#!/bin/sh
# Dựng + render + ghép sheet mọi biến thể giáp P3/P4 cho muu (chạy từ art/): sh gear/P34/muu/build.sh <nam|nu> <p3|p4>
# Godot render có giám sát: quá 300 s coi là treo -> dùng render Python (frames_py) cho biến thể đó (ghi vào fallback.txt).
G=$1; T=$2
B=gear/P34/muu/$G
H=muu_nam; [ "$G" = nu ] && H=muu_nu
export RIG_GODOT=$PWD/$B/godot RIG_SPECS=$B/specs
R() { uv run -q --python 3.12 --with pillow --with numpy --with scipy python "$@"; }
for v in "" full hair fan maska maskb maskhi; do
  c=hero_${H}_${T}$v
  mkdir -p $B/work/py/$c $B/work/godot/$c
  sh rig/run_py.sh $c $B/work/py/$c > $B/work/py/$c.log 2>&1 || { echo "LỖI run_py $c"; tail -3 $B/work/py/$c.log; exit 1; }
  sh rig/render.sh $c > $B/work/godot/$c.render.log 2>&1 &
  pid=$!; n=0
  while kill -0 $pid 2>/dev/null && [ $n -lt 300 ]; do sleep 5; n=$((n+5)); done
  if kill -0 $pid 2>/dev/null; then
    kill $pid 2>/dev/null
    echo "$c: Godot treo >300s -> render Python" | tee -a $B/fallback.txt
    R rig/assemble.py $c $RIG_GODOT/frames_py $B/work/godot/$c --spec $B/specs/$c.py | tail -1
  else
    R rig/assemble.py $c $RIG_GODOT/frames $B/work/godot/$c --spec $B/specs/$c.py | tail -1
  fi
  echo "== $c ($n s)"
done
