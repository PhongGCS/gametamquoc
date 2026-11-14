#!/bin/bash
# Sinh 6 kiểu tóc v2 bằng Muse: món riêng (tóc giả trên đầu vô hình), 3 hướng, xám trung tính (nhuộm bằng modulate), nền magenta.
cd "$(dirname "$0")"
desc() { case $1 in
nam_bui_lech) echo "a man's hair combed neatly back with NO bangs, tied into a small round topknot bun on the crown placed slightly to one side";;
nam_duoi_ngua) echo "a man's hair combed neatly back with NO bangs, tied into a high ponytail at the crown; the ponytail hangs down BEHIND the head to the shoulders, so in the FRONT view only the tied top of the ponytail shows above the head";;
nam_ngan_roi) echo "a man's short messy spiky hair, spiky tufts on top and at the back, a short spiky fringe that stays high on the forehead; in the FRONT view the whole face area below the fringe is EMPTY (magenta shows through: forehead, eyes, cheeks, chin)";;
nu_bui_tram) echo "a woman's long hair combed smoothly back with NO bangs, gathered into a neat round bun on top of the head";;
nu_bui_mai_bang) echo "a woman's hair with straight blunt bangs across the forehead (bangs end ABOVE the eyebrows, the eyes stay uncovered) and a round bun at the top back of the head; in the BACK view the hair fully covers the whole back of the head with no gap or split";;
nu_buoc_nua) echo "a woman's half-up hairstyle: a small bun on top, NO bangs, long straight hair flowing down the BACK to the mid-back; in the SIDE view the long hair falls only behind the ear and the face is fully uncovered; in the FRONT view only two short thin locks hang beside the cheeks";;
esac; }
one() { s=$1; o=raw/muse/hair_${s}.png
  [ -f $o ] && return
  python3 muse.py $o "A single game asset: $(desc $s), drawn three times in a row with equal spacing: FRONT view, SIDE view facing right, BACK view. It is a hair piece shown as if worn on an INVISIBLE head: no head, no face, no skin, no ears, no neck, no body, no person; where the face would be, the magenta background shows through; the forehead hairline is visible in the front view. The face opening is NOT outlined: no line around the face, no line under the chin. Draw it ONLY in neutral grey monochrome: mid grey hair, darker grey shading and strands, very dark grey outline; no other colors. Chibi game art style, thick outline, 2-tone cel shading, light from top-left. Flat solid magenta #FF00FF background, nothing else, no text, no shadow." >/dev/null; echo "$s"; }
export -f one desc
for s in ${@:-nam_bui_lech nam_duoi_ngua nam_ngan_roi nu_bui_tram nu_bui_mai_bang nu_buoc_nua}; do echo $s; done | xargs -P 3 -n 1 bash -c 'one "$0"'
echo DONE
