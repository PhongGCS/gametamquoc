#!/bin/sh
# g.sh <out> <prompt> <model> <aspect> <ref>... — gọi gen.py (key 2, agent P56-chien), 429 thì chờ gọi lại
cd "$(dirname "$0")/../../../.."   # art/
out=$1; pf=$2; model=$3; asp=$4; shift 4
refs=""; for r in "$@"; do refs="$refs --ref $r"; done
for i in 1 2 3 4 5 6; do
  uv run -q --python 3.12 python gear/tools/gen.py P56-chien "$out" --key 2 --prompt-file "$pf" --model $model --aspect $asp $refs > "$out.log" 2>&1
  c=$?; [ $c -ne 5 ] && { tail -2 "$out.log"; echo "exit $c $out"; exit $c; }
  sleep 45
done
