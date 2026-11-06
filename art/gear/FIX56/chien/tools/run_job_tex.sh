#!/bin/sh
# FIX56: bản sao P56/chien/tools/run_job.sh, bước rig dùng run_py_tex.sh
# run_job.sh <job> <hero> <tier> [step...]  — chạy trọn chuỗi cho 1 job (render Godot TUẦN TỰ; quá 5 phút -> dùng render Python)
# step: prep split rig layers anchor fg preview (mặc định tất cả)
set -e
cd "$(dirname "$0")/../../../.."            # art/
J=gear/P56/chien/$1; HERO=$2; T=$3; shift 3
STEPS=${*:-prep split rig layers anchor fg preview}
R() { uv run -q --python 3.12 --with pillow --with numpy --with scipy python "$@"; }
export RIG_GODOT=$PWD/$J/godot RIG_SPECS=$J/specs
for s in $STEPS; do case $s in
 prep)  R $J/tools/prep.py $T down side up ;;
 split) R $J/tools/split.py $T down side up ;;
 rig)
  for v in "" full hair dao maska maskb; do c=hero_${HERO}_${T}$v
    mkdir -p $J/work/py/$c $J/work/godot/$c
    sh gear/FIX56/chien/tools/run_py_tex.sh $c $J/work/py/$c > $J/work/py_$c.log 2>&1 || { echo "run_py lỗi $c"; tail -5 $J/work/py_$c.log; exit 1; }
    sh rig/render.sh $c > $J/work/render_$c.log 2>&1 &
    pid=$!; n=0
    while kill -0 $pid 2>/dev/null; do sleep 5; n=$((n+5)); [ $n -ge 300 ] && break; done
    if kill -0 $pid 2>/dev/null || ! grep -q "animation đã render: 27" $J/work/render_$c.log; then
      echo "$c: Godot treo/lỗi -> dùng render Python"; FR=$RIG_GODOT/frames_py
    else FR=$RIG_GODOT/frames; fi
    R rig/assemble.py $c $FR $J/work/godot/$c --spec $J/specs/$c.py | tail -1 | sed "s/^/$c: /"
    echo "$c $FR" >> $J/work/frames_src.txt
  done ;;
 layers) R $J/tools/layers.py ;;
 anchor) R $J/tools/hand_anchor.py ;;
 fg)     R $J/tools/fg_layer.py ;;
 preview) R $J/tools/preview.py ;;
esac; done
