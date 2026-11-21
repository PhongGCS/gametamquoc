#!/bin/bash
# Sinh 18 mũ (3 hệ × P1–P6) bằng Muse: món riêng, 3 hướng, nền magenta, ô mặt để lộ nền. Dùng chung cho nam / nữ.
# Mũ có dòng trong muse_helmets_v2.txt (vẽ lại 11-21: Chiến P2/P4/P5, Xạ P2/P4, Mưu P1–P6) dùng prompt nguyên văn ở đó; desc() dưới
# chỉ còn đúng cho các mũ khác (khăn quấn P1, Chiến P3/P6, Xạ P3/P5/P6). Ảnh vẽ lại cũ để ở raw/muse/old_1121/ (bản đầu) và old_1121b/ (Mũ Nho bản tạm 43eec775).
# Muse trả WebP dù đuôi .png → chuyển PNG (PIL) trước khi dùng.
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
cung,4) echo "polished steel archer helmet shaped like a rounded cap that hugs the skull, brown leather trim along the rim, a SHORT small green feather tuft on top; the face from the eyebrows to the chin is completely open and empty (magenta shows through), no glass, no visor";;
cung,5) echo "dark green lacquered helmet hugging the skull with a small gold eagle emblem on the brow above the forehead; the face from the eyebrows to the chin is completely open and empty (magenta shows through): no face guard, no strap, no mask, nothing across the eyes or mouth";;
cung,6) echo "jade-green and gold divine archer helmet with two SHORT green-and-gold feathers, feathers no wider than the helmet";;
muu,1) echo "simple soft black cloth scholar cap (futou) sitting on top of the head like a rounded cap, two short black ribbons at the back";;
muu,2) echo "black gauze scholar cap covering only the top and back of the head, face and chin fully open, two short black ribbons at the back";;
muu,3) echo "black official's soft cap that fully covers the top, sides and back of the head down to the ears, with a small silver ornament on the front";;
muu,4) echo "black lacquered official guan hat sitting on top of the head with a gold pin and two short flat side wings";;
muu,5) echo "black and gold scholar guan hat with a small gold crown and a dragon pin, covering the top of the head";;
muu,6) echo "jade-green sage cap that fully covers the top and back of the head, with a SMALL low gold crown band on the front; compact, not tall, no tall ornaments, no wings";;
esac; }
one() { c=$1; p=$2; o=raw/muse/helmet_${c}_p${p}.png
  [ -f $o ] && return
  v2=$(awk -F'\t' -v k="${c}_p${p}" '$1==k {print $2}' muse_helmets_v2.txt)  # mũ vẽ lại 11-21: prompt nguyên văn
  ref=$(awk -F'\t' -v k="${c}_p${p}" '$1==k {print $3}' muse_helmets_v2.txt)  # + ảnh tham chiếu (Mũ Nho: make_cap_ref.py)
  if [ -n "$v2" ]; then python3 muse.py $o "$v2" ${ref:+--ref $ref} >/dev/null; echo "$c p$p (v2)"; return; fi
  python3 muse.py $o "A single game asset: $(desc $c,$p), drawn three times in a row with equal spacing: FRONT view, SIDE view facing right, BACK view. The BACK view is fully closed and solid: the item covers the whole back of the head, no opening, no hole. Only the FRONT view has the face opening. Shown as if worn on an INVISIBLE head: no head, no face, no hair, no person; the face opening and the inside are NOT drawn — the magenta background shows through them. Its colors must clearly differ from skin: no white, no ivory, no cream, no beige. Chibi game art style, thick dark brown outline, 2-tone cel shading, light from top-left. Flat solid magenta #FF00FF background, nothing else, no text, no shadow." >/dev/null; echo "$c p$p"; }
export -f one desc
for c in chien cung muu; do for p in 1 2 3 4 5 6; do echo $c $p; done; done | xargs -P 3 -n 2 bash -c 'one "$0" "$1"'
echo DONE
