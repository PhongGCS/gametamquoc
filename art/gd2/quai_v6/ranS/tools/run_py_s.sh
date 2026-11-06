#!/bin/sh
# Dựng rig S (rig_build_s) + render Python + ghép sheet. Dùng: sh art/gd2/ran_S/tools/run_py_s.sh <code> <out_dir> [frames_dir]
# Không đụng art/rig/* (preview_py.py, assemble.py chỉ được GỌI, đọc RIG_GODOT của nhánh).
set -e
B="$(cd "$(dirname "$0")/.." && pwd)"
cd "$B/../../.."         # art/
export RIG_GODOT="$B/godot"
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
$R "$B/tools/rig_build_s.py" "$B/specs/$1.py" > /dev/null
FR="${3:-$RIG_GODOT/frames_py}"
if [ -z "$3" ]; then
  for d in down up side; do
    [ -f "$RIG_GODOT/rigdata_$1_$d.json" ] && $R rig/preview_py.py $1_$d "$FR"
  done
fi
$R rig/assemble.py $1 "$FR" $2 --spec "$B/specs/$1.py"
