#!/bin/sh
# Dựng + render + ghép 7 biến thể giáp P2 cho 1 hero (TUẦN TỰ). Dùng: sh gear/P2/cung/run_all.sh <nam|nu>  (chạy từ art/)
# Godot quá 300 s -> coi là treo: dùng frame render Python (frames_py) cho biến thể đó.
g=$1; H=gear/P2/cung/$g
export RIG_GODOT=$PWD/$H/godot RIG_SPECS=$H/specs
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
for v in "" full hair bow maska maskb maskonly; do
  c=hero_cung_${g}_p2$v
  mkdir -p $H/work/py/$c $H/work/godot/$c
  sh rig/run_py.sh $c $H/work/py/$c 2>&1 | tail -1 | sed "s/^/[$c py] /"
  if perl -e 'alarm shift; exec @ARGV' 300 sh rig/render.sh $c > $H/work/render_$c.log 2>&1 && grep -q "animation đã render: 27" $H/work/render_$c.log; then
    $R rig/assemble.py $c $RIG_GODOT/frames $H/work/godot/$c --spec $H/specs/$c.py | tail -1 | sed "s/^/[$c godot] /"
  else
    echo "[$c] Godot treo/lỗi -> dùng frames_py"; echo "$c" >> $H/work/py_fallback.txt
    $R rig/assemble.py $c $RIG_GODOT/frames_py $H/work/godot/$c --spec $H/specs/$c.py | tail -1 | sed "s/^/[$c py-fallback] /"
  fi
done
