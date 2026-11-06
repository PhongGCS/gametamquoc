#!/bin/sh
# gen1.sh <tên> <model> <aspect> <ref...> — gọi gen.py (sổ K2:gd2-map_v7b), log ở raw/<tên>.log
B=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v7b
n=$1; m=$2; a=$3; shift 3
R=""; for r in "$@"; do R="$R --ref $r"; done
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art
for try in 1 2 3; do
  uv run -q --python 3.12 python gear/tools/gen.py gd2-map_v7b $B/raw/$n.png --key 2 --prompt-file $B/prompts/$n.txt --model $m --aspect $a $R > $B/raw/$n.log 2>&1
  rc=$?; [ $rc -ne 5 ] && break; sleep 45
done
echo "$n exit $rc" >> $B/raw/gen_exit.log
echo "$(date +%H:%M) | $n | gen xong rc=$rc | $( [ -f $B/raw/$n.png ] && echo có ảnh || echo KHÔNG ảnh) | tiếp: soát ảnh" >> $B/STATUS.md
