#!/bin/sh
# build_props.sh [tên...] — work/src_<tên>.png (hoặc work/txt_<tên>.png nếu có chữ) -> sprites/prop_<tên>.png
# (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v5b
spec() { case $1 in
 wuchao_granary) echo 384x384 360x0;; wuchao_shelter) echo 256x256 220x0;; wuchao_grain_stack|wuchao_grain_stack_burnt) echo 256x256 210x0;;
 wuchao_sacks) echo 128x128 116x0;; wuchao_fence) echo 256x256 248x0;;
 ye_pine) echo 256x256 0x240;; ye_house) echo 256x256 236x0;; ye_firewood) echo 256x256 190x0;; ye_snow_rock) echo 128x128 116x0;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
