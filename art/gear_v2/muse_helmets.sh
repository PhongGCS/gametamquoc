#!/bin/bash
# Sinh 18 mũ (3 hệ × P1–P6) bằng Muse: món riêng, 3 hướng, nền magenta, ô mặt để lộ nền. Dùng chung cho nam / nữ.
cd "$(dirname "$0")"
desc() { case $1 in
chien,1) echo "dark red cloth turban-cap worn on TOP of the head, covering the hair and forehead, knot at the back with two short hanging ends";;
chien,2) echo "Han iron helmet: riveted iron dome, small top spike with a short drooping red tassel, iron ear and neck flaps";;
chien,3) echo "black iron helmet with a red tassel on top, open face";;
chien,4) echo "polished steel Han helmet with bronze trim and a long red tassel plume";;
chien,5) echo "black lacquered helmet with a gold dragon crest and a red plume";;
chien,6) echo "polished steel-blue silver general's helmet with ornate gold trim, a gold phoenix crest and a tall red plume";;
cung,1) echo "dark green cloth turban-cap worn on TOP of the head, covering the hair and forehead, knot at the back with two short hanging ends";;
cung,2) echo "green cloth hood-cap with a brown leather headband, snug on the head, face fully open";;
cung,3) echo "light iron cap helmet with a green tassel";;
cung,4) echo "polished steel light helmet with a green plume and wooden brown trim";;
cung,5) echo "dark green lacquered helmet with a gold eagle crest";;
cung,6) echo "jade-green and gold divine archer helmet with two SHORT green-and-gold feathers, feathers no wider than the helmet";;
muu,1) echo "simple soft black cloth scholar cap (futou) sitting on top of the head like a rounded cap, two short black ribbons at the back";;
muu,2) echo "black gauze scholar cap covering only the top and back of the head, face and chin fully open, two short black ribbons at the back";;
muu,3) echo "black official's guan hat with a silver pin, covering the top of the head";;
muu,4) echo "black lacquered official guan hat sitting on top of the head with a gold pin and two short flat side wings";;
muu,5) echo "black and gold scholar guan hat with a small gold crown and a dragon pin, covering the top of the head";;
muu,6) echo "gold and jade-green immortal sage crown-hat that fully covers the top of the head";;
esac; }
one() { c=$1; p=$2; o=raw/muse/helmet_${c}_p${p}.png
  [ -f $o ] && return
  python3 muse.py $o "A single game asset: $(desc $c,$p), drawn three times in a row with equal spacing: FRONT view, SIDE view facing right, BACK view. The BACK view is fully closed and solid: the item covers the whole back of the head, no opening, no hole. Only the FRONT view has the face opening. Shown as if worn on an INVISIBLE head: no head, no face, no hair, no person; the face opening and the inside are NOT drawn — the magenta background shows through them. Its colors must clearly differ from skin: no white, no ivory, no cream, no beige. Chibi game art style, thick dark brown outline, 2-tone cel shading, light from top-left. Flat solid magenta #FF00FF background, nothing else, no text, no shadow." >/dev/null; echo "$c p$p"; }
export -f one desc
for c in chien cung muu; do for p in 1 2 3 4 5 6; do echo $c $p; done; done | xargs -P 3 -n 2 bash -c 'one "$0" "$1"'
echo DONE
