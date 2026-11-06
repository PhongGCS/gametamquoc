#!/bin/sh
# b.sh <code>: dựng rig (python) + overlay
cd /Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art
RIG_GODOT=$PWD/gd2/quai_v1v2/godot uv run -q --python 3.12 --with pillow --with numpy --with scipy python rig/rig_build.py gd2/quai_v1v2/specs/$1.py 2>&1 | tail -3
uv run -q --python 3.12 --with pillow --with numpy python gd2/quai_v1v2/tools/overlay.py gd2/quai_v1v2/specs/$1.py
