#!/bin/bash
# bake_one.sh <name không hướng>  (vd helmet_chien_nam_p5 | body_nu) → out/sheets/g2_<name>_<dir>[@2x].png
set -e
cd "$(dirname "$0")"; n=$1; c=g2_$n; R=../..
[ -f out/sheets/${c}_up@2x.png ] && exit 0
uv run -q --with pillow python to_rig.py ${n}_down ${n}_side ${n}_up
uv run -q --with pillow --with numpy python make_spec.py $c ${n}_down ${n}_side ${n}_up >/dev/null
NOOUT=""; [[ $n == hair2_* || $n == helmet_* ]] && NOOUT="--no-outline"  # tóc / mũ: nét viền có sẵn trong tranh
cd $R
uv run -q --python 3.12 --with pillow --with numpy --with scipy python art/rig/rig_build.py art/rig/specs/g2/$c.py >/dev/null
sh art/rig/render.sh $c >/dev/null 2>&1
uv run -q --python 3.12 --with pillow --with numpy --with scipy python art/rig/assemble.py $c art/rig/godot/frames art/gear_v2/out/sheets --no-palette $NOOUT --spec art/rig/specs/g2/$c.py >/dev/null 2>&1
rm -rf art/rig/godot/frames/${c}_* art/rig/godot/parts/${c}_* art/rig/godot/${c}_*.tscn art/rig/godot/manifest_${c}.json art/rig/godot/render_log_${c}.txt
echo "ok $n"
