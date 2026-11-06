"""Bản cắt sạch cho nhánh icon: icon_src/weapon_<loai>_p<5|6>.png (64×64, dọc) và _diag (xoay 45°, mũi lên-phải),
ép màu §6 + viền ngoài; icon_src/full/ = ảnh gốc độ phân giải cao (nền trong).
  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/weapon/tools/icon_src.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(A / "tools"))
from process_sprite import add_outer_outline, finish_cell, resize_premult  # noqa: E402

W = A / "gear/P56/weapon"
O = W / "icon_src"
(O / "full").mkdir(parents=True, exist_ok=True)
for f in sorted((W / "work/rgba").glob("weapon_*_p[56].png")):
    shutil.copy(f, O / "full" / f.name)
    for suf, rot in (("", 0), ("_diag", -45)):
        im = Image.open(f).convert("RGBA")
        if rot:
            im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
            im = im.crop(im.getbbox())
        a = np.asarray(im)
        fit = 116                                      # @2x trong ô 128, chừa viền
        s = fit / max(a.shape[:2])
        small = resize_premult(a, (max(1, round(a.shape[1] * s)), max(1, round(a.shape[0] * s))))
        cell = np.zeros((128, 128, 4), np.uint8)
        y0, x0 = (128 - small.shape[0]) // 2, (128 - small.shape[1]) // 2
        cell[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] = small
        c2, c1 = finish_cell(add_outer_outline(cell, 2), (64, 64))
        Image.fromarray(c1).save(O / f"{f.stem}{suf}.png")
        Image.fromarray(c2).save(O / f"{f.stem}{suf}@2x.png")
print(sorted(p.name for p in O.glob("*.png")))
