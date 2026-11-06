"""Kiểm tím Độc #5A2E8F (BRIEF_GD2C): purple.py [--fix HEX] file... — đếm px, --fix đổi sang màu HEX (mặc định #6B3A22)."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
fix = None
if a and a[0] == "--fix":
    fix = tuple(int(a[1][i:i + 2], 16) for i in (1, 3, 5)); a = a[2:]
for f in a:
    im = np.array(Image.open(f).convert("RGBA"))
    m = (im[..., 0] == 0x5A) & (im[..., 1] == 0x2E) & (im[..., 2] == 0x8F) & (im[..., 3] > 0)
    n = int(m.sum())
    if fix and n:
        im[m, :3] = fix; Image.fromarray(im).save(f)
    print(f"{f}: tím {n}" + (f" -> 0 (đổi {a and fix})" if fix and n else ""))
