#!/bin/bash
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7/../..   # art/
for n in w_kich w_dai_kich w_binh_dau w_the_tre; do
  asp=3:4; [ $n = w_binh_dau ] && asp=1:1
  for t in 1 2 3; do
    uv run -q --python 3.12 python gear/tools/gen.py gd2-quai_v7 /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7/source/raw/$n.png --key 2 --prompt-file /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7/source/prompts/$n.txt --model nano-banana --aspect $asp --ref /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/gd2/quai_v7/../quai_v3/source/raw/dagger.png
    c=$?; echo "== $n exit $c"; [ $c -eq 5 ] && { sleep 45; continue; }; [ $c -eq 3 -o $c -eq 4 ] && exit $c; break
  done
done
