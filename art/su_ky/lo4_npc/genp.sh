#!/bin/bash
# genp.sh <pNN> — pdesc/<pNN>.tsv -> praw/<pNN>.png (3x3 chân dung) -> portraits/<mã>.png
set -e
L=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/su_ky/lo4_npc; B=$1; D=$L/pdesc/$B.tsv
cd /Users/phongdo/Downloads/pagoda
n=$(grep -c . $D); ids=$(cut -f1 $D | tr '\n' ' ')
P="A 3x3 grid character sheet of $n separate bust portraits of human people (persons, not animals), same art style, each portrait isolated in its own equal square cell with wide magenta gaps between cells, no borders, no labels, no text, Han dynasty Chinese clothing only, head and shoulders only, whole hat visible with margin above."
i=0; while IFS=$'\t' read id desc; do i=$((i+1)); P="$P ($i) $desc;"; done < $D
[ -f $L/praw/$B.png ] || node tools/gpt-image.mjs $L/praw/$B.png "$P" --style portrait --size 1024x1024 > $L/praw/log_$B.txt 2>&1 || { echo FAIL $B; tail -3 $L/praw/log_$B.txt; exit 1; }
cd server-hero-tam-quoc
uv run -q --with pillow python art/tools/split_grid.py $L/praw/$B.png 3x3 $L/portraits $ids >/dev/null 2>&1
echo DONE $B
