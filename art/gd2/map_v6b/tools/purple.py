"""purple.py <png...> [--fix] — đếm px tím Độc #5A2E8F (alpha>0); --fix đổi sang nâu đỏ #6B3A22 (cả bản @2x nếu có)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
fix = "--fix" in sys.argv
for p in [a for a in sys.argv[1:] if a != "--fix"]:
    for q in [Path(p), Path(p).with_name(Path(p).stem + "@2x.png")]:
        if not q.exists(): continue
        a = np.array(Image.open(q).convert("RGBA"))
        m = np.all(a[..., :3] == (0x5A, 0x2E, 0x8F), -1) & (a[..., 3] > 0)
        n = int(m.sum())
        if fix and n:
            a[m, :3] = (0x6B, 0x3A, 0x22); Image.fromarray(a).save(q)
        print(f"{q.name}: tím {n}{' -> 0' if fix and n else ''}")
