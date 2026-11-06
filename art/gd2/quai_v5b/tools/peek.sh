#!/bin/sh
# peek.sh <code> [dirs...] : render Python nhanh các hướng đã dựng + ghép xem (idle0, walk1, walk4, atk1..5, hurt0, die5)
cd "$(dirname "$0")/../../.."
C=$1; shift
R="uv run -q --python 3.12 --with pillow --with numpy --with scipy python"
export RIG_GODOT=$PWD/gd2/quai_v5b/godot
for d in "$@"; do $R rig/preview_py.py ${C}_$d $RIG_GODOT/frames_py; done
$R - "$C" "$@" <<'PY'
import sys
from pathlib import Path
from PIL import Image
c=sys.argv[1]; ds=sys.argv[2:]
G=Path('gd2/quai_v5b/godot/frames_py')
picks=[('idle',0),('walk',1),('walk',4),('attack',1),('attack',2),('attack',3),('attack',4),('attack',5),('hurt',0),('die',3),('die',5)]
extra=sorted(p.stem for p in (G/f'{c}_{ds[0]}').glob('skill_*.png'))
picks+= [('skill',int(s.split('_')[1])) for s in extra]
W=Image.new('RGBA',(len(picks)*256,len(ds)*256),(125,179,90,255))
for j,d in enumerate(ds):
  for i,(a,f) in enumerate(picks):
    p=G/f'{c}_{d}'/f'{a}_{f}.png'
    if p.exists():
      im=Image.open(p).resize((256,256));W.alpha_composite(im,(i*256,j*256))
W.save('/private/tmp/claude-501/-Users-phongdo-Downloads-pagoda/b5c84282-880b-4028-87aa-e742ac04308e/scratchpad/peek.png')
PY
