#!/bin/sh
# gen 1 ảnh pro, retry exit 5 (429). usage: tools_gen.sh <hero> <tier> <dir> <ref2>   (chạy từ art/)
H=$1; T=$2; D=$3; REF2=$4
R=$PWD/gear/P56/muu/source
G=${H#muu_}
for i in 1 2 3 4 5 6; do
  uv run -q --python 3.12 python gear/tools/gen.py P56-muu $R/raw/${H}_${T}_${D}_v1.png --key 2 --prompt-file $R/prompts/${H}_${T}_${D}.txt --model nano-banana-pro --aspect 3:4 --ref $PWD/buoc2/source/raw/${H}_${D}_rig_v1.png --ref $REF2 >> $R/raw/gen_${H}_${T}_${D}.log 2>&1
  e=$?; echo "exit $e" >> $R/raw/gen_${H}_${T}_${D}.log
  [ $e = 5 ] || exit $e
  sleep 45
done
