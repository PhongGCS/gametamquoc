#!/bin/sh
# build_props.sh [tên...] — work/src_<tên>.png (hoặc work/txt_<tên>.png nếu có chữ) -> sprites/prop_<tên>.png
# (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v4
spec() { case $1 in
 xuzhou_house) echo 256x256 236x0;; xuzhou_shop) echo 256x256 0x236;; xuzhou_stall_blue|xuzhou_stall_brown) echo 256x256 176x0;; xuzhou_well) echo 128x128 0x116;;
 huai_jetty) echo 384x384 360x0;; huai_boat) echo 256x256 236x0;; huai_fish_rack) echo 256x256 220x0;; huai_hut) echo 256x256 0x228;;
 huai_fish_store) echo 384x384 340x0;; huai_reeds) echo 128x128 0x116;; huai_fish_traps) echo 128x128 116x0;; huai_mooring_post) echo 128x128 0x96;;
 mangdang_rocks) echo 256x256 236x0;; mangdang_cave) echo 384x384 360x0;; mangdang_spire) echo 256x256 0x240;; mangdang_tent) echo 256x256 228x0;;
 mangdang_palisade) echo 256x256 248x0;; mangdang_loot) echo 128x128 116x0;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
