"""icon_cape_p1..p4 (64×64): cắt từ ảnh áo choàng nhìn từ sau (gear/cape/work/cape_p<n>_src.png) — hướng down chỉ thấy
mặt lót tối và bị người che nên không đọc được ở icon. Không vẽ khung độ hiếm."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(A / "tools"))
from process_sprite import add_outer_outline, finish_cell, resize_premult  # noqa: E402

for n in range(1, 5):
    src = np.asarray(Image.open(A / f"gear/cape/work/cape_p{n}_src.png").convert("RGBA"))
    h, w = src.shape[:2]
    s = 104 / max(h, w)                                    # @2x: món ~52 px ở 1x, chừa lề
    small = resize_premult(src, (round(w * s), round(h * s)))
    cell = np.zeros((128, 128, 4), np.uint8)
    oy, ox = (128 - small.shape[0]) // 2, (128 - small.shape[1]) // 2
    cell[oy:oy + small.shape[0], ox:ox + small.shape[1]] = small
    c2, c1 = finish_cell(add_outer_outline(cell, 2), (64, 64))
    Image.fromarray(c2).save(A / f"gear/cape/sprites/icon_cape_p{n}@2x.png")
    Image.fromarray(c1).save(A / f"gear/cape/sprites/icon_cape_p{n}.png")
    print(f"icon_cape_p{n}", "chạm mép:", bool(c1[0].any() or c1[-1].any() or c1[:, 0].any() or c1[:, -1].any()))
