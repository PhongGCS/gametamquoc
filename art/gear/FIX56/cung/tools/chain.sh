#!/bin/sh
# post -> fixcut -> fixremnant -> fixspeck -> post --nolayers cho 1 hero p5 (chạy từ art/)
h=$1; T=gear/P56/cung/tools
for s in "post.py $h p5" "fixcut.py $h p5" "fixremnant.py $h p5" "fixspeck.py $h p5" "post.py $h p5 --nolayers"; do
  echo "## $s"; uv run -q --python 3.12 --with pillow --with numpy --with scipy python $T/$s || { echo "LỖI $s"; exit 1; }
done
