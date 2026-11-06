#!/bin/sh
# godot_iou.sh <code>...: 1 lượt Godot (khoá toàn cục) / quái để đối chiếu IoU với frames_py
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art
for c in "$@"; do
  RIG_GODOT=$PWD/gd2/quai_v1v2/godot uv run -q --python 3.12 --with pillow --with numpy --with scipy python rig/rig_build.py gd2/quai_v1v2/specs/$c.py > /dev/null
  RIG_GODOT=$PWD/gd2/quai_v1v2/godot sh gd2/tools/render_locked.sh $c 2>&1 | tail -2
  echo "godot xong $c"
done
