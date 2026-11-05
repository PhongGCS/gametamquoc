#!/bin/sh
# gọi lần lượt các tờ icon qua sổ credit; 429 (exit 5) -> chờ 20 s rồi thử lại (tối đa 30 lần)
cd "$(dirname "$0")/../.."
C=$PWD/gear/C/source; REF=$PWD/icons/source/raw/items_b_v1.png
for g in "$@"; do
  for i in $(seq 1 30); do
    uv run -q --python 3.12 python gear/tools/gen.py C $C/raw/${g}_v1.png --prompt-file $C/prompts/$g.txt \
      --model nano-banana --aspect 1:1 --ref $REF > $C/raw/${g}_v1.log 2>&1
    rc=$?
    echo "$g lần $i: exit $rc"
    [ $rc -eq 5 ] && { sleep 20; continue; }
    [ $rc -eq 3 ] || [ $rc -eq 4 ] && exit $rc
    break
  done
done
