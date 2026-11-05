#!/bin/sh
# Dựng rig + render xem trước bằng Python + ghép sheet. Dùng: sh art/rig/run_py.sh <code> <out_dir>
set -e
cd "$(dirname "$0")/.."
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
$R rig/rig_build.py rig/specs/$1.py > /dev/null
for d in down up side; do $R rig/preview_py.py $1_$d rig/godot/frames_py; done
$R rig/assemble.py $1 rig/godot/frames_py $2
