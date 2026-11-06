#!/bin/sh
# gen1.sh <tên> <model> <aspect> <ref...> — gọi gen.py (sổ K2:gd2-map_v4b), log ở raw/<tên>.log
B=/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/map_v4b
n=$1; m=$2; a=$3; shift 3
R=""; for r in "$@"; do R="$R --ref $r"; done
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art && uv run -q --python 3.12 python gear/tools/gen.py gd2-map_v4b $B/raw/$n.png --key 2 --prompt-file $B/prompts/$n.txt --model $m --aspect $a $R > $B/raw/$n.log 2>&1
echo "$n exit $?" >> $B/raw/gen_exit.log
