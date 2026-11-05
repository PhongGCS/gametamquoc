#!/bin/sh
# P2-chien: dựng rig + render Python + Godot (tuần tự, Godot quá 300 s -> dùng frames_py) + assemble
cd "$(dirname "$0")/../../.."      # art/
for h in ${P2_HEROES:-nu nam}; do
  export RIG_GODOT=$PWD/gear/P2/chien/$h/godot RIG_SPECS=gear/P2/chien/$h/specs
  for v in "" full hair dao maska maskb; do
    c=hero_chien_${h}_p2$v
    mkdir -p gear/P2/chien/$h/work/py/$c gear/P2/chien/$h/work/godot/$c
    sh rig/run_py.sh $c gear/P2/chien/$h/work/py/$c 2>&1 | tail -1
    perl -e 'alarm 300; exec @ARGV' sh rig/render.sh $c > /tmp/p2c_render_$c.log 2>&1
    rc=$?
    if [ $rc -ne 0 ]; then
      echo "GODOT TREO/LỖI $c (rc=$rc) -> dùng frames_py"; FR=$RIG_GODOT/frames_py
    else
      tail -1 /tmp/p2c_render_$c.log; FR=$RIG_GODOT/frames
    fi
    uv run -q --python 3.12 --with pillow --with numpy --with scipy python rig/assemble.py $c $FR gear/P2/chien/$h/work/godot/$c --spec gear/P2/chien/$h/specs/$c.py | tail -1
    echo "== xong $c ($(date +%H:%M:%S))"
  done
done
