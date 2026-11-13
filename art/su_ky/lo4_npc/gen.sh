#!/bin/bash
# gen.sh <batch_name>  — desc/<batch>.tsv: 9 dòng "mã<TAB>mô tả tiếng Anh" -> raw/<batch>.png (lưới 3x3) -> npc/<mã>.png -> sheets/npc_<mã>_down.png
set -e
L=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/su_ky/lo4_npc; B=$1; D=$L/desc/$B.tsv
cd /Users/phongdo/Downloads/pagoda
n=$(grep -c . $D); ids=$(cut -f1 $D | tr '\n' ' ')
P="A 3x3 grid of $n separate full-body chibi NPC characters, all human people (persons, not animals), same art style, front view, idle standing pose, each isolated in its own equal cell with wide magenta gaps, no labels, no text, Han dynasty Chinese clothing only, every character small enough to leave a wide empty magenta margin above the head and hat (nothing touches the cell edges)."
i=0; while IFS=$'\t' read id desc; do i=$((i+1)); r=$(( (i-1)/3+1 )); P="$P ($i, row $r) $desc;"; done < $D
[ -f $L/raw/$B.png ] || node tools/gpt-image.mjs $L/raw/$B.png "$P" --style npc --size 1024x1536 > $L/raw/log_$B.txt 2>&1 || { echo FAIL $B; tail -3 $L/raw/log_$B.txt; exit 1; }
cd server-hero-tam-quoc
uv run -q --with pillow python art/tools/split_grid.py $L/raw/$B.png 3x3 $L/npc $ids 2>&1 | grep -iv '^ok' | tail -9
uv run -q --with pillow python art/tools/make_npc_breath.py $L/sheets $(for x in $ids; do echo $L/npc/$x.png; done) >/dev/null
echo DONE $B
