#!/bin/bash
# Sinh 6 áo choàng (P1–P6, dùng chung 3 hệ, nam / nữ) bằng Muse: món riêng, 3 hướng, nền magenta → raw/muse/cape_p<n>.png
cd "$(dirname "$0")"
desc() { case $1 in
1) echo "plain dark indigo blue (#2E3A6B) rough hemp cloth cape, tied at the neck with a dark cord, reaching the knees";;
2) echo "dark olive green (#3F5A2E) cloth cape with a darker green hem band, round bronze neck clasp, reaching the knees";;
3) echo "dark red (#8E2A22) cape with two round iron clasps on the shoulders, reaching the calves";;
4) echo "deep crimson red (#B01E32) cape with clearly visible vertical cloth folds shaded in darker wine red (#6A1020), ornate bronze lion-head shoulder clasps, a wide gold hem band with a simple repeating cloud scroll pattern, thin gold trim along the side edges, reaching the calves; shaded with darker red shadow folds, not flat, not neon, not saturated pure red";;  # 11-21 vẽ lại (bản cũ đỏ tươi phẳng): chọn 1/6 ảnh, đặt --len 0.88 + defringe.py
5) echo "long black cape with gold dragon embroidery on the back and gold trim, reaching the ankles";;
6) echo "long flowing royal purple and gold celestial cape with ornate gold cloud embroidery, small gold shoulder clasps and vermilion red lining, hanging straight down with no wind (side view narrow, not flared), reaching the ankles";;
esac; }
one() { p=$1; o=raw/muse/cape_p${p}.png
  for try in 1 2 3; do
  [ -f $o ] && [ $(/opt/homebrew/bin/python3.14 -c "from PIL import Image;print(Image.open('$o').width)" 2>/dev/null || echo 0) -ge 1000 ] && return
  rm -f $o
  python3 muse.py $o "A single game asset: a $(desc $p), drawn three times in a row with equal spacing, all three the same height: FRONT view (as seen from the front: only the collar and the two side edges of the cape, the middle where the body would be is EMPTY magenta background), SIDE view facing right (cape hanging from the shoulder down the back, slight backward flare), BACK view (the whole cape seen from behind, fully closed solid cloth from the neck to the hem, no hole, no opening). Shown as if worn by an INVISIBLE chibi person with short wide shoulders: no person, no head, no arms, no body. Colors must clearly differ from skin and beige: no white, no ivory, no cream, no beige, no light brown. Chibi game art style, thick dark brown outline, 2-tone cel shading, light from top-left. Flat solid magenta #FF00FF background, nothing else, no text, no shadow." >/dev/null; echo "p$p"; done; }  # Muse đôi khi trả ảnh nhỏ (498px) → sinh lại
export -f one desc
printf '%s\n' 1 2 3 4 5 6 | xargs -P 3 -n 1 bash -c 'one "$0"'
for f in raw/muse/cape_p*.png; do /opt/homebrew/bin/python3.14 -c "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[1],'PNG')" $f; done
echo DONE
