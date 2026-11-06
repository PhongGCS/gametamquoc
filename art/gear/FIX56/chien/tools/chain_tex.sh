#!/bin/sh
# FIX56: bản sao P56/chien/tools/chain.sh, rig qua run_job_tex.sh
# chain.sh "<job> <hero> <tier>"... — TUẦN TỰ: rig (Godot, quá 300 s -> Python) [+anchor nữ] -> layers34 -> fg -> preview
cd "$(dirname "$0")/../../../.."   # art/
R() { uv run -q --python 3.12 --with pillow --with numpy --with scipy python "$@"; }
W=gear/P56/chien/work
for spec in "$@"; do set -- $spec; J=$1; H=$2; T=$3
  echo "$(date +%H:%M) | $J | render bắt đầu (chain) | tiếp: layers/fg/preview" >> gear/P56/chien/STATUS.md
  rm -f gear/P56/chien/$J/work/frames_src.txt
  st="rig"; [ $H = chien_nu ] && st="rig anchor"
  sh gear/FIX56/chien/tools/run_job_tex.sh $J $H $T $st > $W/rig_$J.log 2>&1 || { echo "$(date +%H:%M) | $J | LỖI render (xem work/rig_$J.log)" >> gear/P56/chien/STATUS.md; continue; }
  R gear/P56/chien/tools/layers34.py $J $H $T > $W/layers_$J.txt 2>&1
  R gear/P56/chien/$J/tools/fg_layer.py > $W/fg_$J.txt 2>&1
  R gear/P56/chien/$J/tools/preview.py > $W/preview_$J.txt 2>&1
  echo "$(date +%H:%M) | $J | render+layers+fg+preview xong: $(grep -c OK $W/rig_$J.log)/6 biến thể OK, nguồn khung: $(cut -d' ' -f2 gear/P56/chien/$J/work/frames_src.txt | xargs -n1 basename | sort | uniq -c | tr '\n' ' ') | tiếp: soi preview" >> gear/P56/chien/STATUS.md
done
