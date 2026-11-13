#!/bin/bash
# Sinh từng món riêng (thân gốc + 1 món, mẫu thiết kế từ ảnh mặc đủ bộ), rồi tách lớp. Chạy từ art/gear_v2.
cd "$(dirname "$0")"
gen() { # g tier slot "mô tả"
  local f=raw/slot/$3_chien_$1_t$2.png
  [ -f "$f" ] && return
  node ../../../tools/gpt-image.mjs $f "Edit the FIRST image (three bald chibi characters in plain beige undershirt and trousers: front, side facing right, back). Keep everything in the first image exactly the same: same pose, same bald head, same face, same undershirt and trousers, same size and same position in each cell. Add ONLY ONE item: $4 — copied exactly in design, colors and details from the warrior in the SECOND image. Han dynasty Chinese style, not Roman, not Japanese. Do not add any other armor, clothes, hat, belt, cape, jewelry or weapon. Thick dark brown outline, 2-tone cel shading, light from top-left. Flat magenta #FF00FF background, no shadow, no text." --style none --size 1536x1024 --quality medium --image raw/body2_$1.png raw/full_chien_$1_t$2.png > raw/slot/$3_chien_$1_t$2.log 2>&1
  uv run -q --with pillow python extract_slot.py raw/body2_$1.png $f out/slot/$3_chien_$1_t$2.png >> raw/slot/$3_chien_$1_t$2.log 2>&1
}
desc() {
  case "$1,$2" in
    00,helmet) echo "the dark red cloth head wrap tied at the back";;
    00,armor) echo "the padded reddish-brown cloth tunic with cross collar (upper body only, covering the undershirt)";;
    00,pants) echo "the plain brown cloth trousers (covering the beige trousers)";;
    00,boots) echo "the straw sandals with leg wraps on the feet";;
    00,gloves) echo "the simple cloth wrist bands on both wrists";;
    00,belt) echo "the plain cloth sash belt around the waist";;
    00,cape) echo "the short rough beige cloth cape on the shoulders";;
    00,neck) echo "the cord necklace with a wooden bead";;
    00,jade) echo "the small green jade disc hanging at the hip";;
    05,helmet) echo "the Han iron helmet: riveted iron dome, small top spike with a short drooping red tassel, iron ear and neck flaps";;
    05,armor) echo "the iron scale lamellar armor with dark red trim and shoulder guards (upper body only)";;
    05,pants) echo "the leather trousers with iron knee plates";;
    05,boots) echo "the brown leather boots";;
    05,gloves) echo "the iron bracers on both forearms";;
    05,belt) echo "the bronze-buckled leather belt around the waist";;
    05,cape) echo "the dark red knee-length cape hanging from the shoulders behind the back";;
    05,neck) echo "the bronze chain necklace with a small medallion";;
    05,jade) echo "the green jade pendant with red tassel hanging at the hip";;
    10,helmet) echo "the polished steel Han helmet with bronze trim and a long red tassel plume";;
    10,armor) echo "the bright polished steel lamellar armor with bronze edges and a tiger face on the chest (upper body only)";;
    10,pants) echo "the steel thigh guards over red trousers";;
    10,boots) echo "the steel-plated boots";;
    10,gloves) echo "the ornate steel gauntlets on both hands and forearms";;
    10,belt) echo "the wide belt with a bronze beast-head buckle";;
    10,cape) echo "the long flowing vermilion red cape hanging from the shoulders behind the back";;
    10,neck) echo "the gold chain necklace with a jade medallion";;
    10,jade) echo "the white jade pendant with a gold tassel hanging at the hip";;
  esac
}
jobs=()
for g in nam nu; do for t in 00 05 10; do for s in helmet armor pants boots gloves belt cape neck jade; do
  jobs+=("$g|$t|$s")
done; done; done
n=0
for j in "${jobs[@]}"; do
  IFS='|' read g t s <<< "$j"
  gen $g $t $s "$(desc $t $s)" &
  n=$((n+1)); [ $((n % 4)) -eq 0 ] && wait
done
wait; echo DONE; ls out/slot | wc -l
