"""
gear/A/tools/cut_thuong_v2.py — thương P1–P4 bản mới (Meshy pro, raw/weapon_thuong_p1-p4_v2.png: mũi lá đối xứng, tua
ở cả 4 cây), cắt bằng đúng split4 / export của weapon_a.py (height_frac 0.98, grip_frac 0.72, ô 32×112).
Tua AI vẽ nâu cam -> đổi sang dải đỏ §6 (#6A2530 / #8E3B32 / #B8322A / #D9433A) theo độ sáng.
Tua = điểm ấm (đỏ/cam) nằm NGOÀI dải cán (bề ngang cán đo ở đoạn cán dưới tua) + phần liền khối với nó.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/A/tools/cut_thuong_v2.py
"""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from weapon_a import export, split4, remove_background  # noqa: E402

GA = HERE.parent
RAW = GA / "raw/weapon_thuong_p1-p4_v2.png"
RED = ["#6A2530", "#8E3B32", "#B8322A", "#D9433A"]


def hx(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def ramp(t):
    cs = np.stack([hx(c) for c in RED])
    xs = np.linspace(0, 1, len(cs))
    t = np.clip(t, 0, 1)
    return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1)


def tassel_mask(p):
    H, W = p.shape[:2]
    a = p[..., 3] > 127
    rgb = p[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.vectorize(lambda r, g, b: colorsys.rgb_to_hsv(r, g, b)[0] * 360, otypes=[float])(
        rgb[..., 0], rgb[..., 1], rgb[..., 2])
    warm = a & (sat > 0.35) & (mx > 0.25) & ((hue < 30) | (hue > 345))
    # dải cán: đo ở 30%–15% cuối (dưới tua, trên chuôi)
    rows = range(int(H * 0.70), int(H * 0.85))
    lefts, rights = [], []
    for y in rows:
        xs = np.nonzero(a[y])[0]
        if len(xs):
            lefts.append(xs.min())
            rights.append(xs.max())
    x0, x1 = int(np.median(lefts)) - 3, int(np.median(rights)) + 3
    outside = warm.copy()
    outside[:, x0:x1 + 1] = False
    outside[: int(H * 0.25)] = False                # không đụng mũi
    lab, n = ndimage.label(outside)
    if not n:
        return np.zeros_like(a), (x0, x1)
    sz = ndimage.sum(outside, lab, range(1, n + 1))
    m = np.isin(lab, 1 + np.nonzero(sz > 150)[0])
    return m, (x0, x1)


def main():
    rgb, fg, _ = remove_background(Image.open(RAW).convert("RGB"))
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    out = GA / "sprites"
    for piece, tier in zip(split4(rgba), ("p1", "p2", "p3", "p4")):
        p = piece.copy()
        m, band = tassel_mask(p)
        L = (p[..., 0] * 0.299 + p[..., 1] * 0.587 + p[..., 2] * 0.114).astype(float)
        if m.any():
            lo, hi = np.percentile(L[m], 5), np.percentile(L[m], 98)
            p[m, :3] = ramp((L[m] - lo) / max(hi - lo, 1)).round().astype(np.uint8)
        Image.fromarray(p).save(GA / f"work/rgba/weapon_thuong_{tier}.png")
        print(f"thuong_{tier}: ảnh {p.shape[1]}×{p.shape[0]}, dải cán x {band}, tua đổi đỏ {int(m.sum())} px")
        export(p, "thuong", tier, out)


if __name__ == "__main__":
    main()
