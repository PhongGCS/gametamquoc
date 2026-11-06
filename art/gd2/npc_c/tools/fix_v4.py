"""Sửa ảnh gốc sau flatten (0 credit):
- tran_dang: khe nan quạt còn sót màu tím (từ nền magenta) -> giấy quạt bóng #D8C3A0.
- mi_truc: áo gấm ra đỏ đục + hoa văn lấm tấm -> áo nâu phẳng 2 tông (#8A5A34 / bóng #6B3A22), lọc đa số khử hoa văn."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
W = Path(__file__).resolve().parents[1] / "work/rgba"
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))

p = W / "npc_tran_dang_v1.png"; a = np.asarray(Image.open(p).convert("RGBA")).copy()
r = a[480:700, 40:330]
m = np.zeros(r.shape[:2], bool)
for c in ("#9261CC", "#6A2530"):
    m |= (r[..., :3] == hx(c)).all(-1)
m &= r[..., 3] > 0
r[m, :3] = hx("#D8C3A0"); print("quạt", m.sum())
Image.fromarray(a).save(p)

p = W / "npc_mi_truc_v1.png"; a = np.asarray(Image.open(p).convert("RGBA")).copy()
LIGHT = [hx(c) for c in ("#8E3B32", "#92533F", "#7E4523", "#A9663E", "#975320")]
DARK = [hx(c) for c in ("#683327", "#78412B")]
y0 = 545
r = a[y0:]
isl = np.zeros(r.shape[:2], bool); isd = np.zeros_like(isl)
for c in LIGHT: isl |= (r[..., :3] == c).all(-1)
for c in DARK: isd |= (r[..., :3] == c).all(-1)
robe = (isl | isd) & (r[..., 3] > 0)
fd = uniform_filter(isd.astype(float), 25) / np.maximum(uniform_filter(robe.astype(float), 25), 1e-6)
dark = robe & (fd > 0.5)
r[robe & ~dark, :3] = hx("#8A5A34"); r[dark, :3] = hx("#6B3A22")
print("áo", robe.sum(), "bóng", dark.sum())
Image.fromarray(a).save(p)
