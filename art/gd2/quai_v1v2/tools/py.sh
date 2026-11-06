#!/bin/sh
# py.sh <code>: dựng + render Python -> sprites/ (bản giao) + sheetview
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art
RIG_GODOT=$PWD/gd2/quai_v1v2/godot RIG_SPECS=gd2/quai_v1v2/specs sh rig/run_py.sh $1 gd2/quai_v1v2/sprites 2>&1 | tail -1
cd gd2/quai_v1v2 && uv run -q --python 3.12 --with pillow python tools/sheetview.py sprites $1
