#!/bin/sh
# hr_run.sh [godot]: dựng 2 rig (ngựa + người), render (python hoặc Godot có khoá), ghép, assemble -> sprites/ (py) | sprites_godot/
set -e
B=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v1b; A=$B/../..
R() { uv run -q --python 3.12 --with pillow --with numpy --with scipy python "$@"; }
cd $A/mount; RIG_GODOT=$B/godot_hr tools/py tools/rig_build.py $B/specs_hr/hr_kv_ngua.py > /dev/null
cd $A; RIG_GODOT=$B/godot R rig/rig_build.py $B/specs_hr/hr_kv_nguoi.py > /dev/null
if [ "$1" = "godot" ]; then
  RIG_GODOT=$B/godot_hr sh gd2/tools/render_locked.sh hr_kv_ngua
  RIG_GODOT=$B/godot sh gd2/tools/render_locked.sh hr_kv_nguoi
  FR=frames; OUT=$B/sprites_godot
else
  for d in down up side downfg upfg; do (cd mount; RIG_GODOT=$B/godot_hr tools/py tools/preview_py.py hr_kv_ngua_$d $B/godot_hr/frames_py > /dev/null); done
  for d in down up side; do RIG_GODOT=$B/godot R rig/preview_py.py hr_kv_nguoi_$d $B/godot/frames_py > /dev/null; done
  FR=frames_py; OUT=$B/sprites
fi
R $B/tools/hr_compose.py $B/godot_hr/$FR $B/godot/$FR $B/godot_hr/${FR}_hr
cd $A/mount; tools/py tools/assemble.py mon_khan_vang_ky_binh $B/godot_hr/${FR}_hr $OUT --spec $B/specs_hr/mon_khan_vang_ky_binh.py | tail -6
