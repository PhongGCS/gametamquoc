#!/bin/bash
# Sinh lại quần (pants) / giày (boots) bằng Muse: món riêng, 3 hướng, nền magenta → raw/muse/{pants,boots}_<hệ>_p<n>.png (dùng chung nam / nữ)
# Dùng: ./muse_legs.sh pants_chien_p1 boots_muu_p6 ...   (bỏ qua file đã có → chạy lại là tiếp)
cd "$(dirname "$0")"
desc() { case $1 in
pants_chien_p1) echo "plain dark red cloth trousers with a dark brown waistband";;
pants_chien_p2) echo "dark red cloth trousers with small dark iron knee guards and a black waistband";;
pants_chien_p3) echo "dark red trousers with a short dark iron lamellar tasset skirt over the hips and red lacing";;
pants_chien_p4) echo "crimson trousers with polished steel plate tassets over the thighs and steel knee guards";;
pants_chien_p5) echo "black trousers with black lacquered lamellar tassets with gold trim over the thighs";;
pants_chien_p6) echo "ornate crimson red trousers with gold-trimmed dark red lamellar tassets, a gold dragon emblem on the front flap and gold knee guards";;
pants_cung_p1) echo "plain forest green cloth trousers with a dark brown waistband";;
pants_cung_p2) echo "forest green trousers with dark brown leather knee patches";;
pants_cung_p3) echo "dark green trousers with dark brown leather thigh guards and leather straps";;
pants_cung_p4) echo "dark green trousers with dark steel lamellar thigh tassets and green cloth trim";;
pants_cung_p5) echo "deep green trousers with layered green lamellar tassets with gold trim";;
pants_cung_p6) echo "ornate emerald green trousers with gold feather-shaped tassets and gold trim";;
pants_muu_p1) echo "plain slate blue loose scholar trousers with a dark navy waistband";;
pants_muu_p2) echo "dark teal scholar trousers with a short teal front cloth apron";;
pants_muu_p3) echo "navy blue scholar trousers with a long navy front robe flap with silver trim";;
pants_muu_p4) echo "deep navy blue trousers with a front robe flap with gold trim";;
pants_muu_p5) echo "dark navy trousers with a front robe flap with gold cloud embroidery";;
pants_muu_p6) echo "ornate royal purple trousers with a purple front robe flap with gold cloud embroidery and gold trim";;
boots_chien_p1) echo "plain dark brown cloth wrap shoes with dark red ankle wraps";;
boots_chien_p2) echo "dark brown leather ankle boots with dark iron toe caps";;
boots_chien_p3) echo "black leather mid-calf boots with dark iron shin plates and red straps";;
boots_chien_p4) echo "polished steel plated mid-calf boots with dark red cuffs";;
boots_chien_p5) echo "black lacquered armored mid-calf boots with gold trim";;
boots_chien_p6) echo "ornate crimson and gold armored mid-calf boots with gold dragon-scale shin plates";;
boots_cung_p1) echo "plain dark brown soft leather ankle shoes with green ankle wraps";;
boots_cung_p2) echo "dark brown leather mid-calf boots with leather laces";;
boots_cung_p3) echo "dark green leather mid-calf boots with brown straps and buckles";;
boots_cung_p4) echo "dark green boots with dark steel shin guards";;
boots_cung_p5) echo "deep green leather boots with gold trim and a gold buckle";;
boots_cung_p6) echo "ornate emerald green boots with gold feather-shaped shin guards";;
boots_muu_p1) echo "plain black cloth scholar shoes with dark navy socks";;
boots_muu_p2) echo "black cloth scholar boots with dark teal cuffs";;
boots_muu_p3) echo "black scholar boots with navy cuffs and silver trim";;
boots_muu_p4) echo "black and navy scholar boots with gold trim";;
boots_muu_p5) echo "dark navy scholar boots with gold cloud embroidery";;
boots_muu_p6) echo "ornate royal purple scholar boots with upturned toes and gold cloud embroidery";;
esac; }
prompt() { k=$1; d=$(desc $k); col="Colors must clearly differ from skin and beige: no white, no ivory, no cream, no beige, no light brown, no tan."
 case $k in
 pants_*) echo "A single game asset: $d, lower body garment only (from the waist down to the ankles), drawn three times in a row with equal spacing, all three the same height: FRONT view, SIDE view facing right, BACK view. Shown as if worn by an INVISIBLE chibi person with short stubby legs: no person, no torso, no shirt, no feet, no shoes. Fairly slim straight legs, not wide at the knees, the two legs touching each other with no gap, legs end at the ankles with a cuff. Every part fully opaque and solid, no transparent or glowing effects. $col Chibi game art style, thick dark brown outline, 2-tone cel shading, light from top-left. Flat solid magenta #FF00FF background, nothing else, no text, no shadow.";;
 boots_*) echo "A single game asset: a pair of $d for a chibi character, short stubby boots (from the shin down to the sole), drawn three times in a row with equal spacing, all three the same height: FRONT view (both boots side by side, toes toward the viewer), SIDE view facing right (the two boots overlapping, toes pointing right), BACK view (both boots side by side, heels toward the viewer). No legs, no person, no pants, the boot tops are closed. Every part fully opaque and solid. $col Chibi game art style, thick dark brown outline, 2-tone cel shading, light from top-left. Flat solid magenta #FF00FF background, nothing else, no text, no shadow.";;
 esac; }
one() { k=$1; o=raw/muse/${k}.png
  for try in 1 2 3; do
  [ -f $o ] && [ $(/opt/homebrew/bin/python3.14 -c "from PIL import Image;print(Image.open('$o').width)" 2>/dev/null || echo 0) -ge 1000 ] && break
  rm -f $o
  python3 muse.py $o "$(prompt $k)" >/dev/null; echo "$k"; done
  /opt/homebrew/bin/python3.14 -c "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[1],'PNG')" $o; }
export -f one desc prompt
printf '%s\n' "$@" | xargs -P 2 -n 1 bash -c 'one "$0"'
echo DONE
