#!/bin/sh
# build_props.sh [tên...] — work/src_<tên>.png (hoặc work/txt_<tên>.png nếu có chữ) -> sprites/prop_<tên>.png
# (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v6
spec() { case $1 in
 xinye_house) echo 256x256 236x0;; xinye_well) echo 128x128 0x116;; xinye_stall) echo 256x256 0x200;; xinye_jars) echo 128x128 116x0;;
 xinye_haystack) echo 256x256 0x130;; xinye_fence) echo 256x256 248x0;;
 bowang_reeds) echo 256x256 240x0;; bowang_tree_burnt) echo 256x256 0x240;; bowang_rocks) echo 256x256 200x0;; bowang_reeds_small) echo 128x128 0x116;;
 bowang_cliff) echo 512x512 496x0;; changban_bridge) echo 512x512 496x0;;
 changban_willow) echo 256x256 0x240;; changban_mound) echo 256x256 240x0;; changban_cart) echo 256x256 220x0;; changban_bundles) echo 128x128 116x0;; changban_basket) echo 128x128 0x84;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
