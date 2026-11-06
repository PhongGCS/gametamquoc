"""remap.py <prop> SRC=DST ... — đổi màu chính xác (đã trong bảng §6) trên sprites/<prop>.png và @2x."""
import sys
import numpy as np
from PIL import Image
name, *pairs = sys.argv[1:]
for suf in ("", "@2x"):
    p = f"sprites/{name}{suf}.png"
    try: a = np.asarray(Image.open(p).convert("RGBA")).copy()
    except FileNotFoundError: continue
    for pr in pairs:
        s, d = pr.split("=")
        s = tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)); d = tuple(int(d[i:i + 2], 16) for i in (0, 2, 4))
        a[np.all(a[..., :3] == s, -1) & (a[..., 3] > 0), :3] = d
    Image.fromarray(a).save(p); print(p)
