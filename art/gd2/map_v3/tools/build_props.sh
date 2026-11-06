#!/bin/sh
# build_props.sh [tên...] — hậu kỳ work/src_<tên>.png -> sprites/prop_<tên>.png (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v3
spec() { case $1 in
 banner) echo 256x256 0x232;; allied_weapon_rack) echo 128x128 0x112;; war_drum) echo 128x128 104x0;; supply_stack) echo 128x128 112x0;;
 allied_command_tent) echo 512x512 488x0;;
 boulders) echo 256x256 220x0;; sishui_reeds) echo 128x128 0x112;; stele) echo 256x256 0x160;; cart_wreck) echo 256x256 200x0;;
 burnt_house_1) echo 256x256 240x0;; burnt_house_2) echo 256x256 240x0;; rubble) echo 256x256 210x0;; burnt_cart) echo 256x256 200x0;;
 pillar_fallen) echo 256x256 236x0;; pillar_broken) echo 256x256 0x236;; palace_well) echo 256x256 180x0;; bronze_ding) echo 128x128 112x0;;
 hulao_gate) echo 512x512 500x0;; hulao_cliff) echo 384x384 368x0;; mountain_peak) echo 384x384 0x368;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
