#!/bin/sh
# hr.sh [godot] : dựng 2 rig (người hr_hb_nguoi, ngựa hr_hb_ngua = Ngựa Hắc) + render Python (mặc định, BẢN GIAO) hoặc frame Godot -> ghép -> sheet mon_ho_bao_ky
cd "$(dirname "$0")/../../.."
Q=gd2/quai_v6b; PY=mount/tools/py; K=${K:-0.8}
if [ "$1" = "godot" ]; then F=frames; OUT=$Q/work/hr_godot; else F=frames_py; OUT=$Q/sprites
  RIG_GODOT=$PWD/$Q/godot $PY $Q/tools/rig_build.py $Q/specs/hr_hb_nguoi.py >/dev/null || exit 1
  RIG_GODOT=$PWD/$Q/godot_ngua $PY mount/tools/rig_build.py $Q/specs/hr_hb_ngua.py >/dev/null || exit 1
  for d in down up side; do RIG_GODOT=$PWD/$Q/godot $PY rig/preview_py.py hr_hb_nguoi_$d $Q/godot/frames_py; done
  for d in down up side downfg upfg; do RIG_GODOT=$PWD/$Q/godot_ngua $PY mount/tools/preview_py.py hr_hb_ngua_$d $Q/godot_ngua/frames_py; done
fi
$PY $Q/tools/hr_compose.py mon_ho_bao_ky hr_hb_nguoi hr_hb_ngua $Q/godot/$F $Q/godot_ngua/$F $Q/godot_hr/$F $K
$PY mount/tools/assemble.py mon_ho_bao_ky $Q/godot_hr/$F $OUT --spec $Q/specs/mon_ho_bao_ky.py
