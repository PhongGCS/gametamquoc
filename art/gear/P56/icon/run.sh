#!/bin/sh
# run.sh <prompt> <out-stem> <ref1> [ref2...] — gọi 1 tờ nano qua sổ credit (key 2, agent P56-icon); 429 -> chờ 40 s, thử lại
cd "$(dirname "$0")/../../.."
D=$PWD/gear/P56/icon; p=$1; o=$2; shift 2
R=""; for r in "$@"; do R="$R --ref $r"; done
for i in $(seq 1 20); do
  uv run -q --python 3.12 python gear/tools/gen.py P56-icon $D/raw/$o.png --key 2 --prompt-file $D/prompts/$p.txt \
    --model nano-banana --aspect 1:1 $R > $D/raw/$o.log 2>&1
  rc=$?; echo "$o lần $i: exit $rc"
  [ $rc -eq 5 ] && { sleep 40; continue; }
  exit $rc
done
