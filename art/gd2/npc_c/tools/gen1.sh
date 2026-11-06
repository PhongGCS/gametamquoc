#!/bin/sh
# Dùng: sh gd2/npc_c/tools/gen1.sh <tên> <model> <ref> [ver]   (chạy từ art/)
P=$(pwd)/gd2/npc_c/source; V=${4:-v1}
uv run -q --python 3.12 python gear/tools/gen.py gd2-npc_c $P/raw/npc_$1_$V.png --key 2 --prompt-file $P/prompts/npc_$1.txt --model $2 --aspect 3:4 --ref $3 > $P/log/$1_$V.log 2>&1
echo "exit $?" >> $P/log/$1_$V.log
