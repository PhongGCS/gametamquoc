#!/bin/sh
# build_props.sh [tên...] — hậu kỳ work/src_<tên>.png -> sprites/prop_<tên>.png (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v4b
spec() { case $1 in
 hapi_sandbags) echo 256x256 236x0;; hapi_flooded_house) echo 256x256 240x0;; hapi_dead_tree) echo 256x256 0x236;; hapi_boat_wreck) echo 256x256 224x0;;
 hapi_wall_ruin) echo 512x512 496x0;;
 shouchun_throne) echo 512x512 470x0;; shouchun_pillar) echo 256x256 0x236;; shouchun_censer) echo 128x128 0x112;; shouchun_screen) echo 256x256 236x0;;
 shouchun_lantern) echo 256x256 0x200;; shouchun_treasure) echo 128x128 116x0;; shouchun_chests) echo 128x128 116x0;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  PYTHONDONTWRITEBYTECODE=1 tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
