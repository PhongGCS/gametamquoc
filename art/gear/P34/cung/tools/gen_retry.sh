#!/bin/sh
# gen_retry.sh <out> <prompt> <ref1> <ref2> : gọi gen.py (pro, key 2), thử lại khi 429 (exit 5)
cd "$(dirname "$0")/../../../.."   # art/
for i in 1 2 3 4 5 6 7 8; do
  uv run -q --python 3.12 python gear/tools/gen.py P34-cung "$1" --key 2 --prompt-file "$2" --model nano-banana-pro --aspect 3:4 --ref "$3" --ref "$4"
  c=$?
  [ $c -ne 5 ] && exit $c
  sleep 40
done
exit 5
