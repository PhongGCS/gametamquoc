#!/bin/sh
# build_props.sh [tên...] — work/src_<tên>.png (hoặc work/txt_<tên>.png nếu có chữ) -> sprites/prop_<tên>.png
# (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v6b
spec() { case $1 in
 jiangling_watergate) echo 384x384 360x0;; jiangling_stakes) echo 256x256 248x0;; jiangling_warship) echo 384x384 360x0;;
 jiangling_boat) echo 256x256 200x0;; jiangling_store) echo 384x384 340x0;; jiangling_tower) echo 256x256 0x236;;
 chibi_cliff) echo 512x512 488x0;; chibi_chained_ships) echo 512x512 496x0;; chibi_fire_boat) echo 256x256 180x0;;
 chibi_wreck) echo 256x256 220x0;; chibi_debris) echo 256x256 200x0;; chibi_chain) echo 128x128 116x0;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
