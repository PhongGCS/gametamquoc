#!/bin/bash
# gen_batch.sh <model> <ref|-> name... : sinh <name>_<suffix>.png tuần tự, thử lại khi 429
cd "$(dirname "$0")/../../.."   # art/
Q=$PWD/gd2/quai_v5
model=$1; ref=$2; suffix=$3; shift 3
for n in "$@"; do
  for t in 1 2 3 4; do
    if [ "$ref" = "-" ]; then R=(); else R=(); IFS=, read -ra RR <<< "${ref//%N%/$n}"; for r in "${RR[@]}"; do R+=(--ref "$r"); done; fi
    uv run -q --python 3.12 python gear/tools/gen.py gd2-quai_v5 $Q/source/raw/${n}_${suffix}.png --key 2 \
      --prompt-file $Q/source/prompts/${n}_${suffix}.txt --model $model --aspect 3:4 "${R[@]}"
    c=$?; echo "== $n exit $c"
    [ $c -eq 5 ] && { sleep 45; continue; }
    [ $c -eq 3 -o $c -eq 4 ] && exit $c
    break
  done
done
