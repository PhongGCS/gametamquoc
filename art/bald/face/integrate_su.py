"""art/bald/face/integrate_su.py — tóc THUẦN hướng nghiêng / sau: lưới face/raw/su12_v1.png (GPT thêm tóc lên đúng đầu trọc
đang dùng, ref face/ref/su12_bald.png) − bản trọc → face/hair_<hero>_<side|up>.png (toạ độ ảnh nguồn rig).
  uv run --python 3.12 --with pillow --with numpy --with scipy python art/bald/face/integrate_su.py"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from align import key
C, R = 384, 341
boxes = json.loads((HERE / "ref/su12_boxes.json").read_text())
gh = Image.open(HERE / "raw/su12_v1.png").convert("RGB").resize((C * 4, R * 3), Image.LANCZOS)
gb = Image.open(HERE / "ref/su12_bald.png").convert("RGB")

def skin(a):
    a = a.astype(int)
    return (a[..., 3] > 0) & (a[..., 0] > 170) & (a[..., 1] > 105) & (a[..., 2] > 60) & (a[..., 0] > a[..., 1]) & (a[..., 1] > a[..., 2])

for i, (k, (box, s, ox, oy)) in enumerate(boxes.items()):
    r, c = divmod(i, 4)
    cb = (c * C, r * R, (c + 1) * C, (r + 1) * R)
    b = key(np.asarray(gb.crop(cb))).copy()
    h = key(np.asarray(gh.crop(cb))).copy()
    # căn: dời (dx, dy) cho bóng phần DƯỚI (cổ, cổ áo, vai — GPT không đổi) + tai trùng bản trọc nhất
    ab = b[..., 3] > 0
    ys_ = np.nonzero(ab.any(1))[0]; cut_ = int(ys_[0] + 0.72 * (ys_[-1] - ys_[0]))
    lowb = ab.copy(); lowb[:cut_] = False
    best = None
    for dy in range(-24, 25):
        for dx in range(-24, 25):
            ah = np.roll(np.roll(h[..., 3] > 0, dy, 0), dx, 1); ah[:cut_] = False
            sc = (ah & lowb).sum() / max(1, (ah | lowb).sum())
            if best is None or sc > best[0]:
                best = (sc, dx, dy)
    sc, dx, dy = best
    h = np.roll(np.roll(h, dy, 0), dx, 1)
    d = np.sqrt(((h[..., :3].astype(int) - b[..., :3].astype(int)) ** 2).sum(-1))
    hm = (h[..., 3] > 0) & ((b[..., 3] == 0) | (d > 70)) & ~skin(h)
    # vùng da mặt bản trọc (co 3 px) mà bản có tóc vẫn là da → không phải tóc; bỏ nét mảnh
    hm = ndimage.binary_opening(hm, np.ones((3, 3)))
    hm = ndimage.binary_closing(hm, np.ones((3, 3))) & (h[..., 3] > 0)
    # cổ áo / giáp đổi màu nhẹ dưới cằm: chỉ giữ mảng dính khối tóc lớn nhất + mảng lớn khác
    lab, n = ndimage.label(hm)
    if n:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        hm = np.isin(lab, [j + 1 for j, z in enumerate(sz) if z > max(60, 0.04 * sz.max())])
    # đưa về toạ độ ảnh nguồn rig (896×1200): cell (x, y) → box0 + (x − ox')/s
    full = np.zeros((1200, 896, 4), np.uint8)
    cell = np.zeros_like(h); cell[hm] = h[hm]
    ox_, oy_ = ox - c * C, oy - r * R
    crop = Image.fromarray(cell)
    w, hh = round(C / s), round(R / s)
    big = crop.resize((w, hh), Image.LANCZOS)
    a = np.asarray(big).copy(); a[..., 3] = np.where(a[..., 3] > 127, 255, 0)
    x0 = int(round(box[0] - ox_ / s)); y0 = int(round(box[1] - oy_ / s))
    im = Image.new("RGBA", (896, 1200)); im.paste(Image.fromarray(a), (x0, y0), Image.fromarray(a))
    hero, dd = k.rsplit("_", 1)
    im.save(HERE / f"hair_{hero}_{dd}.png")
    print(f"{k}: khớp vai {sc:.3f} dời {dx},{dy} tóc {int(hm.sum())} px")
