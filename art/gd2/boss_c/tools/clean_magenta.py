"""Xoá viền magenta sót sau tách nền (ảnh rgba): điểm hồng tím (R,B cao, G thấp) -> màu viền #2A1A12.
  python clean_magenta.py <rgba.png> ..."""
import sys
import numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA")).copy()
    r, g, b, al = [a[..., i].astype(int) for i in range(4)]
    m = (al > 0) & (r > 120) & (b > 110) & (g < r - 50) & (g < b - 40)
    a[m, :3] = (0x2A, 0x1A, 0x12)
    print(p, "sửa", int(m.sum()), "điểm")
    Image.fromarray(a).save(p)
