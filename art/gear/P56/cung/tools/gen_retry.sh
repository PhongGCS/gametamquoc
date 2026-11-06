#!/bin/sh
# gen_retry.sh <model> <out> <prompt> <ref1> [ref2] [ref3] : gọi gen.py (key 2, agent P56-cung), thử lại khi 429 (exit 5)
cd "$(dirname "$0")/../../../.."   # art/
M=$1; O=$2; PR=$3; shift 3
REFS=""; for r in "$@"; do REFS="$REFS --ref $r"; done
for i in 1 2 3 4 5 6 7 8; do
  uv run -q --python 3.12 python gear/tools/gen.py P56-cung "$O" --key 2 --prompt-file "$PR" --model $M --aspect 3:4 $REFS
  c=$?
  [ $c -ne 5 ] && exit $c
  sleep 45
done
exit 5
