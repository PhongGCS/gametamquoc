#!/bin/sh
# FIX56: render PYTHON (rig/run_py.sh -> frames_py) cho 1 job P56/chien, không Godot; rồi [anchor nữ] -> layers34 -> fg -> preview
# py_render.sh <job> <hero> <tier>
cd "$(dirname "$0")/../../../.."   # art/
J=gear/P56/chien/$1; HERO=$2; T=$3
R() { uv run -q --python 3.12 --with pillow --with numpy --with scipy python "$@"; }
export RIG_GODOT=$PWD/$J/godot RIG_SPECS=$J/specs
rm -f $J/work/frames_src.txt
for v in "" full hair dao maska maskb; do c=hero_${HERO}_${T}$v
  mkdir -p $J/work/py/$c $J/work/godot/$c
  sh rig/run_py.sh $c $J/work/py/$c > $J/work/py_$c.log 2>&1 || { echo "run_py lỗi $c"; tail -5 $J/work/py_$c.log; exit 1; }
  R rig/assemble.py $c $RIG_GODOT/frames_py $J/work/godot/$c --spec $J/specs/$c.py | tail -1 | sed "s/^/$c: /"
  echo "$c $RIG_GODOT/frames_py" >> $J/work/frames_src.txt
done
[ $HERO = chien_nu ] && R $J/tools/hand_anchor.py
W=gear/P56/chien/work
R gear/P56/chien/tools/layers34.py $1 $HERO $T > $W/layers_$1.txt 2>&1
R $J/tools/fg_layer.py > $W/fg_$1.txt 2>&1
R $J/tools/preview.py > $W/preview_$1.txt 2>&1
echo "$1 python xong"
