#!/bin/sh
# Kỵ binh Khăn Vàng: dựng lại rig từ spec quai_v1b (chỉ đọc), render Python + Godot (khoá) vào thư mục riêng lubo_fix/kvkb,
# ghép (hr_compose), assemble -> kvkb/sprites_py, kvkb/sprites_godot.
set -e
B=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v1b; A=$B/../..; K=$A/gd2/lubo_fix/kvkb
R() { uv run -q --python 3.12 --with pillow --with numpy --with scipy python "$@"; }
cd $A/mount; RIG_GODOT=$K/godot_hr tools/py tools/rig_build.py $B/specs_hr/hr_kv_ngua.py > /dev/null
cd $A; RIG_GODOT=$K/godot R rig/rig_build.py $B/specs_hr/hr_kv_nguoi.py > /dev/null
for d in down up side downfg upfg; do (cd $A/mount; RIG_GODOT=$K/godot_hr tools/py tools/preview_py.py hr_kv_ngua_$d $K/godot_hr/frames_py > /dev/null); done
for d in down up side; do RIG_GODOT=$K/godot R rig/preview_py.py hr_kv_nguoi_$d $K/godot/frames_py > /dev/null; done
RIG_GODOT=$K/godot_hr sh gd2/tools/render_locked.sh hr_kv_ngua
RIG_GODOT=$K/godot sh gd2/tools/render_locked.sh hr_kv_nguoi
for FR in frames_py frames; do
  R $B/tools/hr_compose.py $K/godot_hr/$FR $K/godot/$FR $K/godot_hr/${FR}_hr
  cd $A/mount; tools/py tools/assemble.py mon_khan_vang_ky_binh $K/godot_hr/${FR}_hr $K/sprites_$FR --spec $B/specs_hr/mon_khan_vang_ky_binh.py | tail -3; cd $A
done
