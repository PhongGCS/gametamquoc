"""P34/chien/tools/clean_src.py <job> <hero> <tier> [min_px=1500] — bỏ mảnh rời nhỏ trong ảnh nguồn rig (work/rgba/*_{face,full,hair}).
Vd nam_p4 side: cung đỏ đỉnh tua mũ CŨ còn sót sau khi thu mũ 92% (682 px, nằm rời trên đầu) -> mảnh rời ~35 px ở sheet 1x."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
A = Path(__file__).resolve().parents[4]
job, hero, tier = sys.argv[1:4]
mn = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
for d in ("down", "side", "up"):
    for v in ("face", "full", "hair"):
        p = A / f"gear/P34/chien/{job}/work/rgba/{hero}_{tier}_{d}_{v}.png"
        im = np.asarray(Image.open(p).convert("RGBA")).copy()
        lab, k = ndimage.label(im[..., 3] > 0, structure=np.ones((3, 3)))
        if k < 2:
            continue
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, k + 1))
        drop = [i + 1 for i, s in enumerate(sz) if s < mn]
        if drop:
            m = np.isin(lab, drop)
            im[m] = 0
            Image.fromarray(im).save(p)
            print(f"{d}/{v}: bỏ {len(drop)} mảnh, {int(m.sum())} px (lớn nhất {int(max(sz[i - 1] for i in drop))})")
