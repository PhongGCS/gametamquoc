#!/bin/bash
# Sinh lại áo giáp (armor) bằng Muse: món riêng, 3 hướng, nền magenta → raw/muse/armor_<hệ>_p<n>.png (dùng chung nam / nữ)
# Dùng: ./muse_armor.sh chien_p6 muu_p1 ...   (bỏ qua file đã có → chạy lại là tiếp)
cd "$(dirname "$0")"
desc() { case $1 in
chien_p1) echo "dark red quilted padded tunic top with a dark brown leather belt and dark red cloth wrist wraps";;
chien_p3) echo "dark iron lamellar armor with dark red lacing and red trim, iron shoulder guards and a wide black leather belt";;
cung_p1) echo "plain forest green short-sleeved tunic top with a dark brown leather shoulder patch and a dark brown belt";;
cung_p5) echo "dark green lamellar armor with gold trim, a gold eagle emblem on the chest, layered green shoulder guards and a dark brown belt";;
muu_p5) echo "dark navy blue scholar robe top with gold dragon embroidery, gold bracers and a dark navy sash";;
chien_p2) echo "dark steel-grey iron scale armor vest over a dark red short-sleeved tunic, red trim, small iron shoulder guards";;
chien_p4) echo "polished steel plate armor with a golden tiger head emblem on the chest, layered steel shoulder pauldrons, dark red belt";;
chien_p5) echo "black lacquered lamellar armor with gold dragon-head shoulder pauldrons, a green jade gem on the chest and a dark brown belt";;
chien_p6) echo "ornate crimson red and gold general's armor: dark red lamellar plates, gold dragon-head shoulder pauldrons, gold chest plate with a ruby gem, red sash belt with gold buckle";;
cung_p2) echo "dark brown leather armor vest with leather shoulder guards and a diagonal strap over a forest green short-sleeved tunic";;
cung_p3) echo "forest green tunic with a dark iron lamellar chest plate, dark brown leather belt and leather bracers";;
cung_p4) echo "dark steel lamellar armor with forest green cloth trim, steel shoulder guards and a round bronze belt buckle";;
cung_p6) echo "emerald green and gold ranger armor with gold feather-shaped shoulder guards, a gold crescent moon emblem on the chest and green bracers";;
muu_p1) echo "plain slate blue scholar robe top with short wide sleeves, a dark navy collar band and a dark navy sash";;
muu_p2) echo "dark teal scholar robe top with short wide sleeves, a brown leather belt and a small brown pouch";;
muu_p3) echo "navy blue scholar robe top with a silver bagua mirror medallion on the chest, dark navy belt and steel bracers";;
muu_p4) echo "deep navy blue robe top with a gold round medallion on the chest, gold trimmed collar and gold belt";;
muu_p6) echo "royal purple Taoist strategist robe top with gold cloud embroidery, gold trimmed collar and a gold yin-yang belt buckle";;
esac; }
one() { k=$1; o=raw/muse/armor_${k}.png
  for try in 1 2 3; do
  [ -f $o ] && [ $(/opt/homebrew/bin/python3.14 -c "from PIL import Image;print(Image.open('$o').width)" 2>/dev/null || echo 0) -ge 1000 ] && break
  rm -f $o
  python3 muse.py $o "A single game asset: a $(desc $k), upper body garment only (from the neck down to the hips, short sleeves covering only the upper arms), drawn three times in a row with equal spacing, all three the same height: FRONT view, SIDE view facing right, BACK view (the back fully closed, no hole). Shown as if worn by an INVISIBLE chibi person with short wide shoulders and a fitted chest: no person, no head, no neck, no hands, no arms, no legs, no pants; the neck opening and the sleeve openings show empty magenta background. Every part fully opaque and solid, no transparent or glowing effects, no cape. Colors must clearly differ from skin and beige: no white, no ivory, no cream, no beige, no light brown, no tan. Chibi game art style, thick dark brown outline, 2-tone cel shading, light from top-left. Flat solid magenta #FF00FF background, nothing else, no text, no shadow." >/dev/null; echo "$k"; done
  /opt/homebrew/bin/python3.14 -c "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[1],'PNG')" $o; }
export -f one desc
printf '%s\n' "$@" | xargs -P 2 -n 1 bash -c 'one "$0"'
echo DONE
