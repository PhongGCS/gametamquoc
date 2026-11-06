#!/bin/sh
# build_props.sh [tên...] — work/src_<tên>.png (hoặc work/txt_<tên>.png nếu có chữ) -> sprites/prop_<tên>.png
# (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v7
spec() { case $1 in
 jiameng_gate) echo 512x512 480x0;; jiameng_command_tent) echo 384x384 360x0;; jiameng_tent) echo 256x256 220x0;; jiameng_weapon_rack) echo 128x128 0x116;;
 jiameng_palisade) echo 256x256 248x0;; jiameng_drum) echo 128x128 0x116;; jiameng_supplies) echo 256x256 0x150;; jiameng_cliff) echo 512x512 496x0;;
 luofeng_tree) echo 256x256 0x240;; luofeng_rocks) echo 256x256 200x0;; luofeng_bush) echo 256x256 220x0;; luofeng_torn_banner) echo 256x256 0x200;; luofeng_white_horse) echo 256x256 240x0;;
 bashu_ancient_tree) echo 256x256 0x244;; bashu_bamboo) echo 256x256 0x240;; bashu_vines) echo 256x256 0x220;; bashu_stream) echo 256x256 240x0;;
 bashu_boulders) echo 256x256 200x0;; bashu_fern) echo 128x128 116x0;; bashu_cliff) echo 512x512 496x0;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
