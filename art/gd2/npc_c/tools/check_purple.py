"""Đếm px tím Độc #5A2E8F + px ngoài bảng §6 cho các file (BRIEF_GD2C)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import palette_from_style_guide
pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert("RGBA")); op = a[..., 3] > 0
    px = a[op][:, :3]
    purple = int(np.all(px == (0x5A, 0x2E, 0x8F), -1).sum())
    cols = {tuple(map(int, c)) for c in np.unique(px, axis=0)}
    bad = sum(int(np.all(px == c, -1).sum()) for c in cols - pal)
    print(f"{Path(f).name}: tím #5A2E8F {purple} px · ngoài §6 {bad} px · alpha {sorted(set(np.unique(a[...,3]).tolist()))[:4]}")
