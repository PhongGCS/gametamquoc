"""FIX56/icon/tools/make_glove.py — bao tay P5/P6 thành ĐÔI (tờ raw/glove_pair_v1.png, 3 cột × 2 hàng, mỗi ô 1 đôi).
Hàng 0 = P5 (đen trung tính, vàng, rồng, ngọc), hàng 1 = P6 (ngà, vàng, đầu hổ); cột = chien, muu, cung (AI đã vẽ cổ găng màu hệ).
Hậu kỳ như P56-icon (cắt khối, khử magenta, ô 128/112, viền 2 px, ép §6, thu 64) + :
  P5 `neutral`: mặt đen/xám bão hoà thấp -> trung tính (không lam) trước khi ép §6; cổ găng màu hệ: `cuff` của make_p56 nếu AI lệch.
  P6 `ivory` (make_p56): ngà ngả hồng -> ngà §6."""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image

H = Path(__file__).resolve().parents[1]
GEAR = H.parents[1]
sys.path.insert(0, str(GEAR / "P56/icon/tools"))
import make_p56 as mp  # noqa: E402

SHEET = str(H / "raw/glove_pair_v1.png")
K = ("chien", "muu", "cung")


def neutral(rgba):
    out = rgba.copy()
    Hs = mp.hsv(rgba)
    h, s, v = Hs[..., 0] * 360, Hs[..., 1], Hs[..., 2]
    m = (rgba[..., 3] > 0) & (s < 0.45) & (v < 0.62) & ~((h > 15) & (h < 75) & (s > 0.25)) & ~((h > 100) & (h < 170) & (s > 0.3)) \
        & ~((h > 195) & (h < 235) & (s > 0.3) & (v > 0.4))     # giữ dải lam cổ găng muu
    new = np.array([colorsys.hsv_to_rgb(250 / 360, 0.08, vv) for vv in v[m]])
    if len(new):
        out[m, :3] = (new * 255).round().astype(np.uint8)
    return out


def build(r, c):
    obj = mp.cm.despill(mp.crop(SHEET, r, c))
    obj = neutral(obj) if r == 0 else mp.ivory(obj, 0)
    cell = mp.add_outer_outline(mp.cm.place(obj, 128, 112), 2)
    return mp.cm.finish(cell, 64)


if __name__ == "__main__":
    (H / "out").mkdir(exist_ok=True)
    for r, p in enumerate((5, 6)):
        for c, k in enumerate(K):
            c2, c1 = build(r, c)
            n = f"icon_glove_{k}_p{p}"
            Image.fromarray(c2, "RGBA").save(H / "out" / f"{n}@2x.png")
            Image.fromarray(c1, "RGBA").save(H / "out" / f"{n}.png")
    print("6 găng")
