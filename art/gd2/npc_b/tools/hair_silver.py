"""Đào Khiêm: Meshy vẽ tóc đen -> đổi sang tóc bạc §6 (#D8D2C4) trong vùng tóc dưới mũ (sau flatten)."""
from pathlib import Path
import numpy as np
from PIL import Image
p = Path(__file__).resolve().parents[1] / "work/rgba/npc_dao_khiem_v1.png"
a = np.asarray(Image.open(p).convert("RGBA")).copy()
MAP = {(0x2B, 0x23, 0x21): (0xD8, 0xD2, 0xC4), (0x1E, 0x16, 0x12): (0x9C, 0x8F, 0x85), (0x52, 0x4D, 0x4A): (0xEF, 0xE8, 0xD8)}
y0, y1, x0, x1 = 163, 420, 262, 668
r = a[y0:y1, x0:x1]
n = 0
for s, d in MAP.items():
    m = (r[..., :3] == s).all(-1) & (r[..., 3] > 0)
    r[m, :3] = d; n += m.sum()
Image.fromarray(a).save(p)
print("đổi", n, "px")
