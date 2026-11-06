"""P56/chien/tools/fillgap.py <job> <hero> <tier> — lấp KHE HẸP kín (≤ ~6 px, co 3 px là mất) trong vùng đầu của ảnh nguồn _full
bằng màu viền #2A1A12: khe giữa mặt và má mũ / nét viền mặt bị đứt sau khi thu mũ (side 92%, up 85%).
Khe rộng (giữa đuôi ngựa và gáy, giữa tay và thân) không đụng. Chạy sau split + clean_src, trước rig."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
A = Path(__file__).resolve().parents[4]
job, hero, tier = sys.argv[1:4]
CUT = 600
for d in ("down", "side", "up"):
    p = A / f"gear/P56/chien/{job}/work/rgba/{hero}_{tier}_{d}_full.png"
    im = np.asarray(Image.open(p).convert("RGBA")).copy()
    op = im[..., 3] > 0
    holes = ndimage.binary_fill_holes(op) & ~op
    holes[CUT:] = False
    lab, n = ndimage.label(holes)
    fill = np.zeros_like(holes)
    for i in range(1, n + 1):
        c = lab == i
        if not ndimage.binary_erosion(c, iterations=3).any():
            fill |= c
    im[fill] = (0x2A, 0x1A, 0x12, 255)
    Image.fromarray(im).save(p)
    print(f"{d}: lấp {int(fill.sum())} / {int(holes.sum())} px khe kín vùng đầu")
