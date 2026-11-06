#!/bin/sh
# build_props.sh [tên...] — work/src_<tên>.png (hoặc work/txt_<tên>.png nếu có chữ) -> sprites/prop_<tên>.png
# (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v5
spec() { case $1 in
 guandu_command_tent) echo 512x512 488x0;; guandu_tent) echo 256x256 220x0;; guandu_weapon_rack) echo 128x128 0x112;;
 guandu_palisade) echo 256x256 248x0;; guandu_rampart) echo 384x384 368x0;; guandu_supply_cart) echo 256x256 0x170;; guandu_catapult) echo 256x256 0x236;;
 baima_chariot_wreck) echo 384x384 340x0;; baima_spears) echo 128x128 0x116;; baima_rocks) echo 256x256 200x0;; baima_dry_grass) echo 128x128 0x100;; baima_torn_banner) echo 256x256 0x196;;
 yanjin_pier) echo 384x384 360x0;; yanjin_ferry) echo 256x256 240x0;; yanjin_mooring_post) echo 128x128 0x96;; yanjin_hut) echo 256x256 0x228;; yanjin_cargo) echo 256x256 200x0;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
