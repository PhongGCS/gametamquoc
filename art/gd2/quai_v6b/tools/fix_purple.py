"""fix_purple.py <png...> : kiểm tím Độc (BRIEF_GD2C) — điểm ảnh thuộc họ #5A2E8F (gốc + bóng + sáng theo §5) trên sprite KHÔNG phải độc
-> màu bảng §6 gần nhất (Lab) ngoài họ tím. In số px trước/sau."""
import colorsys, sys
from pathlib import Path
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide, srgb_to_lab
pal = palette_from_style_guide()[1]
def fam(c):
    h, l, s = colorsys.rgb_to_hls(*(np.array(c) / 255))
    return 0.66 < h < 0.85 and s > 0.3          # tím (hue 240–306°)
purple = np.array([c for c in pal if fam(c)])
keep = np.array([c for c in pal if not fam(c)])
kl = srgb_to_lab(keep)
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA")).copy()
    rgb = a[..., :3].astype(float)
    m = (a[..., 3] > 0) & np.isin(rgb.reshape(-1, 3).view([("", float)] * 3), purple.view([("", float)] * 3)).reshape(m_shape := a.shape[:2]) if False else None
    m = np.zeros(a.shape[:2], bool)
    for c in purple:
        m |= (a[..., 3] > 0) & np.all(rgb == c, -1)
    n0 = int(m.sum())
    if n0:
        lab = srgb_to_lab(rgb[m])
        idx = np.argmin(((lab[:, None] - kl[None]) ** 2).sum(-1), 1)
        a[m, :3] = keep[idx].astype(np.uint8)
        Image.fromarray(a).save(p)
    m2 = np.zeros(a.shape[:2], bool)
    for c in purple:
        m2 |= (a[..., 3] > 0) & np.all(a[..., :3].astype(float) == c, -1)
    print(Path(p).name, "tím trước", n0, "sau", int(m2.sum()))
