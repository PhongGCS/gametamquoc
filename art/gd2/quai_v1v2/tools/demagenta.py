"""Xoá viền hồng magenta sót sau tách nền (r,b cao, g thấp) trong work/rgba/<tên>.png (ghi đè)."""
import sys, numpy as np
from PIL import Image
for n in sys.argv[1:]:
    p = f"work/rgba/{n}.png"; a = np.asarray(Image.open(p)).copy()
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    m = (r > 110) & (b > 100) & (g < 0.55 * np.minimum(r, b)) & (a[..., 3] > 0)
    a[m, 3] = 0; Image.fromarray(a).save(p); print(n, "xoá", int(m.sum()), "px")
