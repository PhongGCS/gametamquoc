#!/bin/sh
# Thú cưỡi: dựng rig + render Python (xem nhanh) hoặc Godot (bản giao) + ghép sheet ô 160×128.
#   sh art/mount/run_py.sh <code> [godot]
set -e
cd "$(dirname "$0")"
M="$(pwd)"
export RIG_GODOT="$M/godot"
C=$1
tools/py tools/rig_build.py specs/$C.py
if [ "$2" = "godot" ]; then
  sh render.sh $C; F=godot/frames; O=sprites
else
  for d in down up side downfg upfg; do tools/py tools/preview_py.py ${C}_$d godot/frames_py; done
  F=godot/frames_py; O=work/sheet_py
fi
tools/py tools/assemble.py $C $F $O --spec specs/$C.py
