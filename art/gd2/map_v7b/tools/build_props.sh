#!/bin/sh
# build_props.sh [tên...] — work/src_<tên>.png (hoặc work/txt_<tên>.png nếu có chữ) -> sprites/prop_<tên>.png
# (process_sprite chung: xoá nền, viền 2 px, bảng §6, pivot giữa đáy cách 8 px)
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v7b
spec() { case $1 in
 dingjun_tent) echo 256x256 236x0;; dingjun_drum) echo 128x128 0x112;; dingjun_boulders) echo 256x256 200x0;; dingjun_rampart) echo 256x256 248x0;;
 dingjun_pine) echo 256x256 0x240;; dingjun_rock) echo 128x128 116x0;; dingjun_peak) echo 512x512 496x0;;
 hanzhong_weapon_rack) echo 128x128 116x0;; hanzhong_censer) echo 128x128 116x0;; hanzhong_cart) echo 256x256 180x0;; hanzhong_crates) echo 128x128 116x0;;
 hanzhong_yamen) echo 384x384 360x0;; hanzhong_granary) echo 384x384 368x0;;
 esac; }
for n in "$@"; do set -- $(spec $n); src=work/src_$n.png; [ -f work/txt_$n.png ] && src=work/txt_$n.png
  tools/py ../../tools/process_sprite.py $src sprites/prop_$n.png --cell $1 --fit $2 --outline 2 --pivot-x center; done
