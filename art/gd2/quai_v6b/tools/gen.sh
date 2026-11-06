#!/bin/bash
# gen.sh <model> <name> <ref_abs> : sinh source/raw/<name>.png (prompt source/prompts/<name>.txt), thử lại khi 429
cd "$(dirname "$0")/../../.."   # art/
Q=$PWD/gd2/quai_v6b
for t in 1 2 3 4; do
  uv run -q --python 3.12 python gear/tools/gen.py gd2-quai_v6b $Q/source/raw/$2.png --key 2 \
    --prompt-file $Q/source/prompts/$2.txt --model $1 --aspect 3:4 --ref "$3"
  c=$?; echo "== $2 exit $c"
  [ $c -eq 5 ] && { sleep 45; continue; }
  exit $c
done
