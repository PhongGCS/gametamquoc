"""Tách ảnh gốc Meshy (source/*.png) thành lớp RGBA dùng cho dựng frame (source/cut_*.png).

- dragon_h  -> cut_dragon.png  : rồng nằm ngang, đã "duỗi thẳng" sống lưng (đầu bên phải), alpha theo độ sáng.
- meteor    -> cut_meteor.png  : thiên thạch, bỏ nền trắng (flood-fill từ mép).
- impact    -> cut_burst.png   : chớp nổ hình sao (bỏ đĩa đất phía dưới), alpha theo độ sáng.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

D = Path(__file__).resolve().parents[1] / "source"


def lum_alpha(rgb, lo=10, hi=150):
    m = rgb.max(2)
    a = np.clip((m - lo) / (hi - lo), 0, 1)
    return a


def save(rgb, a, name):
    rgba = np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8)
    Image.fromarray(rgba).save(D / name)
    print(name, rgba.shape)


def dragon():
    rgb = np.asarray(Image.open(D / "dragon_h.png").convert("RGB")).astype(float)
    a = lum_alpha(rgb)
    H, W = a.shape
    ys = np.arange(H)[:, None]
    body = (rgb.max(2) > 200) & (rgb[..., 2] > 120)   # thân sáng (lõi vàng nhạt)
    w = body.sum(0)
    cy = np.where(w > 3, (body * ys).sum(0) / np.maximum(w, 1), np.nan)
    xs = np.arange(W)
    ok = ~np.isnan(cy)
    cy = np.interp(xs, xs[ok], cy[ok])
    cy = ndimage.gaussian_filter1d(cy, 25)
    # đầu (x > 1000): giữ nguyên hình, không uốn
    neck = 960
    cy[neck:] = cy[neck]
    # duỗi: mỗi cột dịch dọc để sống lưng về giữa
    mid = H / 2
    out_rgb = np.zeros_like(rgb)
    out_a = np.zeros_like(a)
    for x in range(W):
        sh = cy[x] - mid
        out_a[:, x] = ndimage.shift(a[:, x], -sh, order=1, mode="constant")
        for c in range(3):
            out_rgb[:, x, c] = ndimage.shift(rgb[:, x, c], -sh, order=1, mode="constant")
    # cắt bbox
    m = out_a > 0.03
    yy, xx = np.where(m)
    y0, y1, x0, x1 = yy.min() - 4, yy.max() + 5, xx.min() - 4, xx.max() + 5
    rgb_c, a_c = out_rgb[y0:y1, x0:x1], out_a[y0:y1, x0:x1]
    # bỏ nhân trước (ảnh nền đen = premultiplied) -> màu thật
    un = rgb_c / np.maximum(a_c[..., None], 1e-3)
    un = np.where(a_c[..., None] > 0.02, un, 0)
    save(np.clip(un, 0, 255), a_c, "cut_dragon.png")
    print("spine y in cut:", mid - y0, "len", x1 - x0)


def meteor():
    rgb = np.asarray(Image.open(D / "meteor.png").convert("RGB")).astype(float)
    near_white = (255 - rgb.min(2)) < 14
    lab, _ = ndimage.label(near_white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    a = (~bg).astype(float)
    a = ndimage.binary_opening(a > 0.5, iterations=1).astype(float)
    # vệt kem nhạt ở đuôi -> bán trong suốt theo độ "trắng"
    whiteness = rgb.min(2) / 255
    a = a * np.clip(1.6 - 1.2 * whiteness, 0.35, 1)
    yy, xx = np.where(a > 0)
    y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    save(rgb[y0:y1, x0:x1], a[y0:y1, x0:x1], "cut_meteor.png")


def burst():
    rgb = np.asarray(Image.open(D / "impact.png").convert("RGB")).astype(float)
    a = lum_alpha(rgb, 20, 170)
    # bỏ đĩa đất: ít bão hoà (be/nâu nhạt) ở phần dưới
    mx, mn = rgb.max(2), rgb.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    H, W = a.shape
    yy = np.arange(H)[:, None] * np.ones((1, W))
    disc = (yy > 600) & (sat < 0.62) & (mx < 250)
    a = np.where(disc, 0, a)
    a *= np.clip((900 - yy) / 260, 0, 1)
    # hạt đá nâu: giữ
    un = rgb / np.maximum(a[..., None], 1e-3)
    un = np.where(a[..., None] > 0.02, np.clip(un, 0, 255), 0)
    un = np.where(a[..., None] > 0.02, rgb, 0)
    m = a > 0.03
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    save(un[y0:y1, x0:x1], a[y0:y1, x0:x1], "cut_burst.png")
    print("burst center in cut:", 512 - x0, 470 - y0)


if __name__ == "__main__":
    dragon()
    meteor()
    burst()
