#!/bin/bash
# Áo choàng / dây chuyền / ngọc bội dùng chung (cls = x): 1 lần gọi mỗi phẩm × giới, ảnh mẫu = 4 hàng thân gốc.
cd "$(dirname "$0")"; unset PW TAG
g=$1; p=$2
case $p in
1) C="a dark indigo blue (#2E3A6B) rough hemp cloth cape tied at the neck, reaching the knees (must NOT be beige: clearly darker than the undershirt)"; N="a simple cord necklace with one round wooden bead"; J="a small plain green jade disc hanging at the right hip on a cord";;
2) C="a dark olive green (#3F5A2E) cloth cape with brown leather trim on the edges, reaching the knees (must NOT be beige or brown)"; N="a bronze chain necklace with a small round bronze medallion"; J="a green jade bi disc with a red tassel hanging at the right hip";;
3) C="a dark red (#8E2A22) cape reaching the knees, fastened with iron clasps on both shoulders"; N="a silver chain necklace with a round mirror pendant"; J="a carved green jade pendant with silver cap and blue tassel at the right hip";;
4) C="a crimson cape with bronze shoulder clasps, reaching the calves"; N="a gold chain necklace with a jade medallion"; J="a white jade pendant with a gold tassel at the right hip";;
5) C="a long black cape with gold dragon embroidery and gold trim, reaching the ankles"; N="a black-gold dragon necklace with an emerald"; J="a dark green jade dragon pendant with gold fittings at the right hip";;
6) C="a long flowing white-gold celestial cape with vermilion red lining, reaching the ankles"; N="a white-gold necklace with a glowing sun pendant"; J="a glowing white-gold celestial jade pendant with red tassel at the right hip";;
esac
n=x_${g}_p$p
[ -f raw/p4/${n}_C.png ] || node ../../../tools/gpt-image.mjs raw/p4/${n}_C.png "Edit this image: a grid of 4 rows × 3 columns (front, side facing right, back) of the same bald chibi character in a plain beige undershirt and trousers. Row 1: keep unchanged. Row 2: add ONLY $C, hanging from the shoulders behind the back (visible behind the body in front view, fully visible in back view). Row 3: add ONLY $N, worn around the neck. Row 4: add ONLY $J. Nothing else added. Three Kingdoms Han dynasty style. EXACTLY 3 figures per row. Keep the exact same character in every row (same pose, same bald head, same face, same size and position), rows evenly spaced exactly as in the input. Thick dark brown outline, 2-tone cel shading, light from top-left. Flat magenta #FF00FF background, no shadow, no text." --style none --size 1024x1536 --quality low --image raw/p4/refA_$g.png > raw/p4/${n}_C.log 2>&1
uv run -q --with pillow --with numpy python p4.py split $g x $p C >> raw/p4/${n}_C.log 2>&1; tail -1 raw/p4/${n}_C.log
