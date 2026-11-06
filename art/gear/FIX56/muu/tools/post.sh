#!/bin/sh
# FIX56 muu: sau render <g> p5 (chạy từ art/): layers56 + fg + preview
g=$1
R() { uv run -q --python 3.12 --with pillow --with numpy --with scipy python "$@"; }
R gear/P56/muu/tools/layers56.py $g p5
TIER=p5 R gear/P56/muu/$g/tools/fg.py
TIER=p5 R gear/P56/muu/$g/tools/preview.py
