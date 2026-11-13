#!/bin/bash
# gen_slot3.sh g tier s1 s2 s3 — 1 lần gọi = 3 món, 1 ảnh mẫu. Chạy từ art/gear_v2.
cd "$(dirname "$0")"
g=$1; t=$2; shift 2
desc() { sed -n "s/^    $1,$2) echo \"\(.*\)\";;$/\1/p" gen_slots.sh; }
rows=""; i=2
for s in "$@"; do rows="$rows Row $i: add ONLY $(desc $t $s)."; i=$((i+1)); done
[ $# -lt 3 ] && rows="$rows Row 4: keep it unchanged, add nothing."
out=raw/slot3/out_${g}_t${t}_$(IFS=_; echo "$*").png
[ -f "$out" ] || node ../../../tools/gpt-image.mjs "$out" "Edit this image. It is a grid: 4 rows × 3 columns (front, side facing right, back). Row 1 (top) is the DESIGN REFERENCE: a fully equipped Han dynasty Chinese warrior — keep row 1 unchanged. Rows 2, 3, 4 each show the same bald chibi character in a plain beige undershirt and trousers. In each of rows 2–4 keep everything exactly the same (same pose, same bald head, same face, same undershirt and trousers, same size and position) and add ONLY the ONE item named for that row, copied exactly in design, colors and details from the warrior in row 1. Han dynasty style, not Roman, not Japanese. Nothing else added to those rows: no other armor, clothes, hat, belt, cape, jewelry or weapon.$rows Thick dark brown outline, 2-tone cel shading. Flat magenta #FF00FF background, no shadow, no text." --style none --size 1024x1536 --quality medium --image raw/slot3/ref_${g}_t${t}.png > "${out%.png}.log" 2>&1
uv run -q --with pillow python slot3.py split $g $t "$@" >> "${out%.png}.log" 2>&1
tail -2 "${out%.png}.log"
