#!/bin/bash
# Đặt 6 kiểu tóc Muse (raw/muse/hair_<g>_<kiểu>.png) vào khung thân → out/norm/hair2_<g>_full_<kiểu>_<dir>.png
cd "$(dirname "$0")"; P=${PY:-python3}
pl() { s=$1; shift; g=${s%%_*}; st=${s#*_}; $P muse_place.py raw/muse/hair_$s.png hair2_${g}_full_$st --one-scale --grey "$@"; }
pl nam_bui_lech    --wk 1.12 --top 0.06 --flip-side
pl nam_duoi_ngua   --wk 1.12 --top 0.06 --flip-side --dx -0.18
pl nam_ngan_roi    --wk 1.12 --top 0.06 --dx -0.15
pl nu_bui_tram     --wk 1.12 --top 0.06
pl nu_bui_mai_bang --wk 1.12 --top 0.14 --flip-side --dx -0.12 --top-side 0.2
pl nu_buoc_nua     --wk 1.12 --top 0.06 --dx -0.22
