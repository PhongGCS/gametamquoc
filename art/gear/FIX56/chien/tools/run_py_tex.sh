#!/bin/sh
# FIX56: bản sao art/rig/run_py.sh, chỉ thay rig_build.py bằng rig_build_tex.py (thân sau tay side có hoa văn)
# Dựng rig + render xem trước bằng Python + ghép sheet. Dùng: sh art/rig/run_py.sh <code> <out_dir>
# Chỉ render các hướng có trong spec (DIRS). RIG_GODOT: project Godot riêng của nhánh (xem render.sh).
# RIG_SPECS (tuỳ chọn): thư mục chứa spec, mặc định rig/specs (giáp theo phẩm: gear/specs).
set -e
cd "$(dirname "$0")/../../../.."
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
G="${RIG_GODOT:-rig/godot}"
$R gear/FIX56/chien/tools/rig_build_tex.py "${RIG_SPECS:-rig/specs}/$1.py" > /dev/null
for d in down up side; do
  if [ -f "$G/rigdata_$1_$d.json" ]; then $R rig/preview_py.py $1_$d "$G/frames_py"; fi
done
$R rig/assemble.py $1 "$G/frames_py" $2 --spec "${RIG_SPECS:-rig/specs}/$1.py"
