"""
gear/tools/despeckle.py — xoá chấm mờ lẻ (vết viền mũ cũ còn sót quanh đầu, alpha thấp) trong sheet giáp hero_*_p*.

  uv run --with pillow --with numpy python art/gear/tools/despeckle.py [files...]

Điểm có alpha < 128 mà ≤ 2 trong 8 điểm quanh nó đặc (alpha ≥ 128) → trong suốt. Viền khử răng cưa của thân
(luôn sát điểm đặc) giữ nguyên. In số điểm đã xoá mỗi file.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SPR = Path(__file__).resolve().parents[3] / "client/assets/sprites"
files = [Path(f) for f in sys.argv[1:]] or sorted(SPR.glob("hero_*_p[0-6]_*.png"))
for f in files:
    if "_fg_" in f.name:
        continue
    a = np.asarray(Image.open(f).convert("RGBA")).copy()
    al = a[..., 3]
    solid = (al >= 128).astype(np.int32)
    p = np.pad(solid, 1)
    n = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - solid
    kill = (al > 0) & (al < 128) & (n <= 2)
    if kill.any():
        a[kill, 3] = 0
        Image.fromarray(a).save(f)
    print(f.name, int(kill.sum()))
