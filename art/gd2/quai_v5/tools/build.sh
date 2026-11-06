#!/bin/sh
# build.sh <code> [dirs...] : rig_build + peek (Python)
cd "$(dirname "$0")/../../.."
export RIG_GODOT=$PWD/gd2/quai_v5/godot
uv run -q --python 3.12 --with pillow --with numpy --with scipy python rig/rig_build.py gd2/quai_v5/specs/$1.py > /dev/null || exit 1
sh gd2/quai_v5/tools/peek.sh "$@"
