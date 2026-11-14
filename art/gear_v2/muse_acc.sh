#!/bin/bash
# Sinh lại phụ kiện bằng Muse: bao tay (gloves_<hệ>_p<n>), đai (belt_<hệ>_p<n>), dây chuyền (neck_p<n>), ngọc bội (jade_p<n>)
# → raw/muse/<key>.png (dùng chung nam / nữ). Dùng: ./muse_acc.sh gloves_chien_p1 belt_muu_p3 neck_p2 ...  (bỏ qua file đã có)
cd "$(dirname "$0")"
desc() { case $1 in
gloves_chien_p1) echo "dark red cloth wrist wraps bound with dark brown leather straps";;
gloves_chien_p2) echo "dark brown leather bracers with iron studs";;
gloves_chien_p3) echo "dark iron lamellar bracers with dark red lacing";;
gloves_chien_p4) echo "polished steel plate bracers with gold trim";;
gloves_chien_p5) echo "black lacquered bracers with gold dragon scale pattern";;
gloves_chien_p6) echo "ornate crimson red and gold dragon bracers with a ruby gem";;
gloves_cung_p1) echo "forest green cloth wrist wraps with dark brown cords";;
gloves_cung_p2) echo "dark brown leather archer bracers with lacing";;
gloves_cung_p3) echo "dark green leather bracers with dark iron plates";;
gloves_cung_p4) echo "dark steel bracers with forest green cloth trim";;
gloves_cung_p5) echo "dark green bracers with gold trim and a gold eagle emblem";;
gloves_cung_p6) echo "emerald green and gold feather-patterned bracers";;
gloves_muu_p1) echo "slate blue cloth wrist cuffs with dark navy bands";;
gloves_muu_p2) echo "dark teal cloth cuffs with brown leather straps";;
gloves_muu_p3) echo "navy blue cuffs with polished steel bands";;
gloves_muu_p4) echo "deep navy blue cuffs with gold bands";;
gloves_muu_p5) echo "dark navy cuffs with gold cloud embroidery";;
gloves_muu_p6) echo "royal purple cuffs with gold trim and jade studs";;
belt_chien_p1) echo "dark brown leather belt with a plain iron buckle";;
belt_chien_p2) echo "black leather belt with iron studs and a square iron buckle";;
belt_chien_p3) echo "wide black leather belt with dark red trim and an iron buckle";;
belt_chien_p4) echo "dark red belt with a golden tiger head buckle";;
belt_chien_p5) echo "black lacquered belt with gold plates and a gold dragon buckle";;
belt_chien_p6) echo "crimson red sash belt with gold plates and a big gold buckle with a ruby";;
belt_cung_p1) echo "dark brown cord belt with a small wooden toggle";;
belt_cung_p2) echo "dark brown leather belt with a small pouch";;
belt_cung_p3) echo "forest green cloth belt with a dark leather strap and bronze buckle";;
belt_cung_p4) echo "dark green leather belt with a round bronze buckle";;
belt_cung_p5) echo "dark green belt with gold trim and a gold eagle buckle";;
belt_cung_p6) echo "emerald green and gold belt with a gold crescent moon buckle";;
belt_muu_p1) echo "dark navy cloth sash tied in a knot";;
belt_muu_p2) echo "dark teal cloth sash with a brown cord";;
belt_muu_p3) echo "navy blue sash with a silver round buckle";;
belt_muu_p4) echo "deep navy sash with a gold round buckle";;
belt_muu_p5) echo "dark navy sash with gold embroidery and a jade buckle";;
belt_muu_p6) echo "royal purple sash with a gold yin-yang buckle";;
neck_p1) echo "simple dark brown cord necklace with a small red wooden bead pendant";;
neck_p2) echo "black cord necklace with a dark green jade bead pendant";;
neck_p3) echo "silver chain necklace with a round silver medallion";;
neck_p4) echo "gold chain necklace with a red ruby pendant";;
neck_p5) echo "gold necklace with a green jade dragon pendant";;
neck_p6) echo "ornate gold necklace with a big glowing purple amethyst pendant";;
jade_p1) echo "small round dark green jade disc pendant with a red tassel";;
jade_p2) echo "round green jade bi disc with a red knot and red tassel";;
jade_p3) echo "carved green jade pendant with a dark blue tassel";;
jade_p4) echo "white-green jade pendant in a gold frame with a red tassel";;
jade_p5) echo "emerald jade dragon pendant with gold cap and a red tassel";;
jade_p6) echo "imperial jade pendant with gold phoenix frame and a purple tassel";;
esac; }
prompt() { k=$1; d=$(desc $k); S="Chibi game art style, thick dark brown outline, 2-tone cel shading, light from top-left. Every part fully opaque and solid, no glow. Colors must clearly differ from skin and beige: no white, no cream, no beige, no tan. Flat solid magenta #FF00FF background, nothing else, no text, no shadow, no person, no body, no hands."
case $k in
gloves_*) echo "A single game asset: a pair of $d, forearm guards only (no hands, no fingers): exactly two pieces side by side with a wide gap, both standing upright vertical, each a short tube about twice as tall as wide, front view. $S";;
belt_*) echo "A single game asset: a $d, drawn three times in a row with equal spacing, as if worn around the waist of an INVISIBLE chibi person: FRONT view (straight-on at eye level, NOT from above: a flat horizontal band with the buckle in the center, the inside of the ring is never visible), SIDE view facing right, BACK view. Each view is a horizontal band much wider than tall. $S";;
neck_*) echo "A single game asset: a $d, drawn three times in a row with equal spacing, as if worn by an INVISIBLE chibi person: FRONT view (U-shaped chain hanging on the chest with the pendant at the bottom center), SIDE view facing right (short chain slanting down to the pendant), BACK view (only a thin chain arc). $S";;
jade_*) echo "A single game asset: one $d, hanging vertically from a short cord loop at the top, front view, centered, alone. $S";;
esac; }
one() { k=$1; o=raw/muse/${k}.png
  for try in 1 2 3; do
  [ -f $o ] && [ $(/opt/homebrew/bin/python3.14 -c "from PIL import Image;print(Image.open('$o').width)" 2>/dev/null || echo 0) -ge 1000 ] && break
  rm -f $o; sz=1536x1024; [[ $k == jade_* ]] && sz=1024x1536
  python3 muse.py $o "$(prompt $k)" --size $sz >/dev/null; echo "$k"; done
  /opt/homebrew/bin/python3.14 -c "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[1],'PNG')" $o; }
export -f one desc prompt
printf '%s\n' "$@" | xargs -P 2 -n 1 bash -c 'one "$0"'
echo DONE
