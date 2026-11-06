"""P56/chien/tools/dropface.py <job> <hero> <tier> [max_px=8000] — CHỈ ảnh nguồn _face: bỏ mảng rời (≠ thân chính) nằm trong vùng đầu
(y < 600), vd tai hướng side của nữ P6 (má mũ đã tách khỏi mặt -> tai rời khỏi mặt -> sheet giáp có mảnh rời khi ride_walk).
Ảnh _full giữ nguyên -> phần đó sang lớp mũ (hiệu ảnh full - face); bản không mũ dùng tóc chung (có tai gốc)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
A = Path(__file__).resolve().parents[4]
job, hero, tier = sys.argv[1:4]
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 8000
for d in ("down", "side", "up"):
    p = A / f"gear/P56/chien/{job}/work/rgba/{hero}_{tier}_{d}_face.png"
    im = np.asarray(Image.open(p).convert("RGBA")).copy()
    lab, n = ndimage.label(im[..., 3] > 0, structure=np.ones((3, 3)))
    if n < 2:
        continue
    sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    main = 1 + int(np.argmax(sz))
    for i in range(1, n + 1):
        if i == main or sz[i - 1] > mx:
            continue
        ys = np.nonzero((lab == i).any(1))[0]
        if ys.max() < 600:
            im[lab == i] = 0
            print(f"{d}: bỏ mảng rời vùng đầu {int(sz[i - 1])} px (y {ys.min()}-{ys.max()})")
    Image.fromarray(im).save(p)
