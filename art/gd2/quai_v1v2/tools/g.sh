#!/bin/bash
# g.sh <out_name> <prompt_name> <model> <aspect> ref...   (gọi gen.py qua sổ, thử lại khi 429)
Q=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v1v2
out=$1; pr=$2; m=$3; asp=$4; shift 4
refs=(); for r in "$@"; do refs+=(--ref "$r"); done
cd $Q/../..
for t in 1 2 3 4; do
  uv run -q --python 3.12 python gear/tools/gen.py gd2-quai_v1v2 $Q/source/raw/$out.png --key 2 --prompt-file $Q/source/prompts/$pr.txt --model $m --aspect $asp "${refs[@]}" > $Q/work/gen_$out.log 2>&1
  e=$?; [ $e -ne 5 ] && break; sleep 45
done
echo "$out exit $e" >> $Q/work/gen_$out.log; echo "$out exit $e"
