"""In bbox (1x) từng ô của sheet: python bbox.py <sheet.png>"""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[..., 3]
names = ["idle", "walk", "attack", "hurt", "die", "skill"]
for r in range(a.shape[0] // 256):
    out = []
    for c in range(8):
        m = a[r * 256:(r + 1) * 256, c * 256:(c + 1) * 256] > 40
        if not m.any(): continue
        ys, xs = np.nonzero(m)
        out.append(f"{xs.min()}-{xs.max()}/{ys.min()}-{ys.max()}")
    print(names[r], " ".join(out))
