"""
art/vfx2/cung_v3/tools/build.py — k_4 Thiên Tiễn Giáng Thế (bộ skill v3, blend THƯỜNG trên nhân vật).

3 file: fx_thien_tien_tu (tụ lực), fx_xuyen_van (đạn, lặp), fx_thien_tien_no (nổ).
Ảnh gốc Meshy ở source/: arrow_solid (mũi tên đặc, nền trắng), rune_circle (vòng phù văn, nền đen),
leaves (lá, nền đen — dùng lại của nhánh cung v2).
Dựng ở 2x rồi thu 1x. Ảnh ghép premultiplied RGBA ("over"); ánh sáng (glow) dựng ở trường sáng L
rồi đổi sang alpha theo độ sáng (to_prem). Màu ép về 13 bậc lục + vàng kim (PAL).

Chạy: cd art/vfx2/cung_v3 && uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py [tên...]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[2]          # server-hero-tam-quoc/
SRC = HERE / "source"
OUT = HERE / "sprites"
PRE = HERE / "preview"
CLIENT = ROOT / "client/assets/sprites"
OUT.mkdir(exist_ok=True)
PRE.mkdir(exist_ok=True)

PAL_HEX = ["1F5A32", "2E7D45", "3E8E4E", "52B060", "7EE07E", "A8F0A0", "D2FAC8", "F0FFE0",
           "9C7A22", "C9A035", "E8C547", "F5DC7A", "FFF2B8"]
PAL = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in PAL_HEX], float)
PURPLE = np.array([0x5A, 0x2E, 0x8F], float)

GREEN = np.array((0x7E, 0xE0, 0x7E)) / 255
LGREEN = np.array((0xA8, 0xF0, 0xA0)) / 255
DGREEN = np.array((0x3E, 0x8E, 0x4E)) / 255
MINT = np.array((0xF0, 0xFF, 0xE0)) / 255
GOLD = np.array((0xE8, 0xC5, 0x47)) / 255
GOLD2 = np.array((0xFF, 0xF2, 0xB8)) / 255
GOLD3 = np.array((0xF5, 0xDC, 0x7A)) / 255
TAU = 2 * math.pi


# ================================================================ tiện ích
def resize(L, w, h):
    ch = [np.asarray(Image.fromarray(L[..., i].astype(np.float32), "F").resize((max(1, w), max(1, h)), Image.LANCZOS))
          for i in range(L.shape[2])]
    return np.clip(np.stack(ch, 2), 0, None)


def rotate(L, deg, order=1):
    return np.clip(ndimage.rotate(L, deg, axes=(1, 0), reshape=True, order=order), 0, None)


def blit_add(dst, src, x, y, k=1.0):
    x, y = int(round(x)), int(round(y))
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    sx0, sy0, dx0, dy0 = max(0, -x), max(0, -y), max(0, x), max(0, y)
    dx1, dy1 = min(W, x + w), min(H, y + h)
    if dx1 > dx0 and dy1 > dy0 and k > 0:
        dst[dy0:dy1, dx0:dx1] += k * src[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]


def blit_over(dst, src, x, y, k=1.0):
    """dst, src: premult RGBA."""
    x, y = int(round(x)), int(round(y))
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    sx0, sy0, dx0, dy0 = max(0, -x), max(0, -y), max(0, x), max(0, y)
    dx1, dy1 = min(W, x + w), min(H, y + h)
    if dx1 > dx0 and dy1 > dy0 and k > 0:
        s = min(k, 1.0) * src[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
        d = dst[dy0:dy1, dx0:dx1]
        d[:] = s + d * (1 - s[..., 3:4])


def to_prem(L, gamma=0.7, boost=1.0):
    """Trường sáng -> premult RGBA cho blend thường (alpha theo độ sáng)."""
    m = L.max(2)
    a = np.clip(m * boost, 0, 1) ** gamma
    rgb = np.clip(L / np.maximum(m, 1e-4)[..., None], 0, 1)
    return np.concatenate([rgb * a[..., None], a[..., None]], 2)


def light_over(P, L, gamma=0.7, boost=1.0):
    blit_over(P, to_prem(L, gamma, boost), 0, 0)


def glow_dot(r, color, k=1.0):
    n = int(r * 3) + 2
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    g = np.exp(-((xx ** 2 + yy ** 2) / max(r, 0.5) ** 2) * 1.5)
    return g[..., None] * color[None, None] * k, n


def star(r, color, arms=4, rot=0.0, sharp=24):
    n = int(r) + 2
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(float)
    ang = np.arctan2(yy, xx) - rot
    d = np.hypot(xx, yy)
    spike = np.abs(np.cos(ang * arms / 2)) ** sharp
    g = np.clip(1 - d / r, 0, 1) ** 2 * (0.2 + spike) + np.exp(-(d / (r * 0.14 + 0.5)) ** 2)
    return np.clip(g, 0, 1.5)[..., None] * color[None, None], n


def add_star(L, x, y, r, color, k=1.0, arms=4, rot=0.0, sharp=24):
    if r < 1 or k <= 0:
        return
    g, n = star(r, color, arms, rot, sharp)
    blit_add(L, g, x - n, y - n, k)


def add_dot(L, x, y, r, color, k=1.0):
    if k <= 0:
        return
    g, n = glow_dot(r, color)
    blit_add(L, g, x - n, y - n, k)


def ell_ring(L, cx, cy, R, sq, width, color, k=1.0, fill=0.0):
    """Vòng elip (mặt đất) cộng vào L — chỉ tính trong khung bao."""
    if k <= 0 or R <= 0:
        return
    pad = width * 3 + 2
    x0, x1 = int(cx - R - pad), int(cx + R + pad)
    y0, y1 = int(cy - R * sq - pad), int(cy + R * sq + pad)
    H, W = L.shape[:2]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    d = np.hypot(xx - cx, (yy - cy) / sq)
    g = np.exp(-((d - R) / width) ** 2)
    if fill:
        g = g + fill * np.clip(1 - d / R, 0, 1) ** 0.7
    L[y0:y1, x0:x1] += k * g[..., None] * color[None, None]


def edge_fade(img, px, top=None):
    h, w = img.shape[:2]
    t = top or px
    fy = np.minimum(np.clip(np.arange(h) / t, 0, 1), np.clip(np.arange(h)[::-1] / px, 0, 1))
    fx = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / px, 0, 1)
    return img * (fy[:, None] * fx[None, :])[..., None]


def quantize(rgb):
    wts = np.array([0.35, 0.5, 0.15])
    d = (((rgb[:, None, :] - PAL[None]) ** 2) * wts).sum(2)
    return PAL[d.argmin(1)]


def prem_to_rgba(P):
    a = np.clip(P[..., 3], 0, 1)
    rgb = P[..., :3] / np.maximum(a, 1e-4)[..., None] * 255
    out = np.zeros(P.shape[:2] + (4,), np.uint8)
    m = a > 1.5 / 255
    out[m, :3] = quantize(np.clip(rgb[m], 0, 255)).astype(np.uint8)
    out[..., 3] = np.round(a * 255).astype(np.uint8)
    out[~m] = 0
    return out


def down2(arr):
    h, w = arr.shape[:2]
    return arr.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))


# ================================================================ nguồn
_cache = {}


def arrow_solid():
    """Mũi tên đặc (premult RGBA) nằm ngang hướng phải, cắt sát. Nền trắng gốc -> tách bằng loang từ mép."""
    if "arrow" in _cache:
        return _cache["arrow"]
    a = np.asarray(Image.open(SRC / "arrow_solid.png").convert("RGB"), float) / 255
    white = a.min(2) > 0.80
    lab, _ = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    fg = ndimage.binary_opening(fg, iterations=1)
    lab2, n = ndimage.label(fg)
    sizes = ndimage.sum(fg, lab2, range(1, n + 1))
    fg = lab2 == (1 + int(np.argmax(sizes)))
    fg = ndimage.binary_fill_holes(fg)
    ys, xs = np.where(fg)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    alpha = ndimage.gaussian_filter(fg.astype(float), 0.7)[y0:y1, x0:x1]
    rgb = a[y0:y1, x0:x1]
    # viền đen gốc -> lục sẫm (giữ khối, hợp dải)
    dark = rgb.max(2) < 0.25
    rgb[dark] = np.array((0x1F, 0x5A, 0x32)) / 255
    P = np.concatenate([rgb * alpha[..., None], alpha[..., None]], 2)
    P = np.pad(P, ((4, 4), (4, 4), (0, 0)))
    _cache["arrow"] = P
    return P


def arrow_scaled(length):
    """Mũi tên đặc dài `length` px (2x): trả P, (tipx, tipy), (tailx)."""
    P = arrow_solid()
    s = length / P.shape[1]
    h = max(4, int(round(P.shape[0] * s)))
    Q = resize(P, length, h)
    Q[..., 3] = np.clip(Q[..., 3], 0, 1)
    Q[..., :3] = np.minimum(Q[..., :3], Q[..., 3:4])
    a = Q[..., 3]
    cols = np.where(a.max(0) > 0.5)[0]
    tipx = cols.max()
    tipy = int(np.argmax(a[:, max(0, tipx - 2)]))
    return Q, tipx, tipy


def arrow_down(length, tilt=0.0):
    """Mũi tên đặc chĩa XUỐNG (xoay +90° rồi nghiêng `tilt`°); trả P, (tipx, tipy) của đầu mũi trong ảnh."""
    Q, tx, ty = arrow_scaled(length)
    # thêm lề để xoay không cắt
    pad = 50
    Q = np.pad(Q, ((pad, pad), (pad, pad), (0, 0)))
    tx, ty = tx + pad, ty + pad
    deg = -90 + tilt          # ndimage.rotate axes=(1,0): góc dương = ngược chiều kim đồng hồ trên ảnh
    R = rotate(Q, deg)
    # tìm mũi: điểm đặc thấp nhất
    a = R[..., 3]
    rows = np.where(a.max(1) > 0.5)[0]
    by = rows.max()
    bx = int(np.mean(np.where(a[by] > 0.3)[0]))
    R[..., 3] = np.clip(R[..., 3], 0, 1)
    R[..., :3] = np.minimum(R[..., :3], R[..., 3:4])
    return R, bx, by


def rune_src(D):
    key = ("rune", D)
    if key in _cache:
        return _cache[key]
    a = np.asarray(Image.open(SRC / "rune_circle.png").convert("RGB"), float) / 255
    m = a.max(2, keepdims=True)
    thr = 0.12
    L = a * (np.clip((m - thr) / (1 - thr), 0, 1) / np.maximum(m, 1e-4))
    # chỉ lấy hình tròn chính (bỏ sao ở góc ngoài vòng)
    h, w = L.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(xx - w / 2, yy - h / 2)
    L *= np.clip((w * 0.485 - r) / 6, 0, 1)[..., None]
    L = resize(L, D, D)
    _cache[key] = L
    return L


def rune_ground(R, rot, sq=0.45):
    """Vòng phù văn bán kính R (2x), xoay `rot` độ, ép dẹt sq (mặt đất). Trả trường sáng."""
    D = int(R * 2)
    src = rune_src(512)
    r = np.clip(ndimage.rotate(src, rot, axes=(1, 0), reshape=False, order=1), 0, None)
    return resize(r, D, max(4, int(D * sq)))


def leaves(size2x):
    key = ("leaves", size2x)
    if key in _cache:
        return _cache[key]
    a = np.asarray(Image.open(SRC / "leaves.png").convert("RGB"), float) / 255
    m = a.max(2, keepdims=True)
    L = a * (np.clip((m - 0.03) / 0.97, 0, 1) / np.maximum(m, 1e-4))
    lab, n = ndimage.label(ndimage.binary_dilation(L.max(2) > 0.08, iterations=3))
    out = []
    for sl in ndimage.find_objects(lab):
        c = L[sl]
        if c.shape[0] < 40:
            continue
        s = size2x / max(c.shape[:2])
        out.append(resize(c, max(2, int(c.shape[1] * s)), max(2, int(c.shape[0] * s))))
    _cache[key] = out
    return out


def outline_glow(P, rad, color, k=1.0):
    """Hào quang quanh vật đặc (trường sáng cùng cỡ P)."""
    a = ndimage.gaussian_filter(P[..., 3], rad)
    return a[..., None] * color[None, None] * k


def dissolve(P, amount, seed):
    """Tan rã vật đặc: amount 0..1 (1 = mất hết), mép tan lóe vàng (trả P', trường sáng mép)."""
    if amount <= 0:
        return P, None
    rng = np.random.default_rng(seed)
    h, w = P.shape[:2]
    n = ndimage.gaussian_filter(rng.uniform(0, 1, (h, w)), 2.2)
    n = (n - n.min()) / (n.max() - n.min() + 1e-6)
    # tan từ đuôi (trên) xuống mũi: thêm gradient theo y
    g = np.linspace(0, 1, h)[:, None] * 0.35
    v = n * 0.65 + (1 - g)
    v = (v - v.min()) / (v.max() - v.min() + 1e-6)
    thr = amount
    keep = np.clip((v - thr) / 0.06, 0, 1)
    edge = np.exp(-((v - thr) / 0.05) ** 2) * (P[..., 3] > 0.3)
    return P * keep[..., None], edge[..., None] * GOLD2[None, None]


# ================================================================ k_4: tụ lực
def fx_thien_tien_tu():
    W = H = 512
    N = 8
    cx, cy = 256, 256            # tâm ô = thân (chân + (0,-48)) — 2x
    fx, fy = 256, 352            # chân
    ox, oy = 262, 262            # quả cầu tụ lực (ngực/tay)
    rng = np.random.default_rng(21)
    # hạt hút vào: (góc, bán kính đầu, thời điểm bắt đầu, màu)
    parts = [(rng.uniform(0, TAU), rng.uniform(160, 225), rng.uniform(-1.2, 3.6), rng.uniform()) for _ in range(34)]
    lv = leaves(30)
    frames = []
    for f in range(N):
        P = np.zeros((H, W, 4))
        Lg = np.zeros((H, W, 3))
        # ---- vòng phù văn dưới chân: nở 0.55→1 (f0-2), xoay, bừng f4-5, tắt f6-7
        grow = min(1.0, 0.55 + 0.45 * f / 2)
        Rr = 190 * grow
        bright = [0.55, 0.7, 0.8, 0.9, 1.15, 1.35, 0.8, 0.4][f]
        ru = rune_ground(Rr, 22 * f, 0.42)
        blit_add(Lg, ru, fx - ru.shape[1] / 2, fy - ru.shape[0] / 2, bright)
        ell_ring(Lg, fx, fy, Rr * 1.04, 0.42, 4, GOLD, 0.6 * bright)
        if f in (4, 5):
            ell_ring(Lg, fx, fy, Rr * (0.8 + 0.25 * (f - 4)), 0.42, 10, GOLD2, 0.55)
        light_over(P, Lg, 0.75)

        L = np.zeros((H, W, 3))
        # ---- cột sáng mảnh từ vòng bốc lên (f3-7)
        for j in range(10):
            th = TAU * j / 10 + 0.3
            px = fx + math.cos(th) * Rr * 0.85
            py = fy + math.sin(th) * Rr * 0.85 * 0.42
            u = (f - 2.5 - (j % 3) * 0.4) / 3.0
            if 0 < u < 1:
                ln = 70 + 90 * u
                top = py - ln - 60 * u
                yy = np.arange(int(ln))
                prof = np.sin(np.pi * yy / ln) ** 1.5
                col = np.zeros((int(ln), 9, 3))
                xs = np.exp(-((np.arange(9) - 4) / 1.6) ** 2)
                col[:] = (prof[:, None] * xs[None])[..., None] * (GOLD3 if j % 2 else LGREEN)[None, None]
                blit_add(L, col, px - 4, top, 0.8 * math.sin(math.pi * u))
        # ---- hạt sáng xoáy hút vào quả cầu (f0-5)
        for th0, r0, t0, c in parts:
            for sub in range(4):                 # vệt đuôi: 4 vị trí lùi thời gian
                p = (f - t0 - sub * 0.18) / 2.4
                if not (0 <= p <= 1) or f >= 6:
                    continue
                r = r0 * (1 - p) ** 1.4
                th = th0 + 2.2 * p
                x = ox + math.cos(th) * r
                y = oy + math.sin(th) * r * 0.8
                k = (1 - sub * 0.28) * min(1, p * 5 + 0.3)
                add_dot(L, x, y, 4.6 - sub * 0.7, GOLD2 if c > 0.35 else MINT, k * 1.2)
        # ---- lá xoáy quanh người, bán kính co dần
        for i in range(6):
            th = TAU * i / 6 + f * 0.75
            rad = 165 - 70 * min(1, f / 5)
            x = cx + math.cos(th) * rad
            y = cy + 10 - 70 * ((i % 3) - 1) * 0.6 + math.sin(th) * rad * 0.35
            depth = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(th))
            fade = 1.0 if f < 6 else (0.6 if f == 6 else 0.25)
            leaf = rotate(lv[i % len(lv)], math.degrees(th) * 1.5 + i * 47)
            s = 0.75 + 0.45 * depth
            leaf = resize(leaf, int(leaf.shape[1] * s), int(leaf.shape[0] * s))
            if f >= 6:                           # bị thổi bật ra ngoài
                x += math.cos(th) * 40 * (f - 5)
                y += math.sin(th) * 15 * (f - 5)
            blit_add(L, leaf, x - leaf.shape[1] / 2, y - leaf.shape[0] / 2, 1.0 * depth * fade)
        # ---- quả cầu năng lượng: lớn dần, nổ chớp ở f5 (client phóng tên lúc 0,35 s ≈ f5.6)
        orb = [10, 15, 21, 27, 34, 30, 0, 0][f]
        if orb:
            add_dot(L, ox, oy, orb * 1.2, GREEN, 0.7)
            add_dot(L, ox, oy, orb * 0.6, MINT, 1.0)
            add_star(L, ox, oy, orb * 2.6, GOLD2, 0.9, 4, f * 0.35)
            # tia sáng xoay quanh cầu
            n = 64 + int(orb * 3)
            yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(float)
            ang = np.arctan2(yy, xx)
            d = np.hypot(xx, yy)
            rays = np.abs(np.cos((ang - f * 0.22) * 4)) ** 30 + 0.6 * np.abs(np.cos((ang + f * 0.3) * 6 + 0.5)) ** 50
            R_ = (rays * np.exp(-d / (orb * 2.2)) * np.clip(d / 8, 0, 1) * np.clip((n - d) / 25, 0, 1))[..., None]
            blit_add(L, R_ * (GOLD * 0.8 + GREEN * 0.3)[None, None], ox - n, oy - n, 0.9 if f < 5 else 1.2)
        if f == 5:
            add_star(L, ox, oy, 150, GOLD2, 0.85, 8, 0.2, 40)
        if f in (6, 7):                          # vòng lóe loang ra sau khi phóng
            q = f - 5
            ring = np.zeros_like(L)
            ell_ring(ring, ox, oy, 60 + 55 * q, 0.9, 5, GOLD2, 0.9 / q)
            L += ring
            for j in range(10):
                th = TAU * j / 10 + 0.2
                add_dot(L, ox + math.cos(th) * (70 + 60 * q), oy + math.sin(th) * (60 + 50 * q), 2.6, GOLD3, 1.1 / q)
        light_over(P, L, 0.72)
        frames.append(edge_fade(P, 14))
    return frames, (W // 2, H // 2), 16


# ================================================================ k_4: đạn (lặp)
def fx_xuyen_van():
    W, H, N = 768, 352, 8          # 1x 384x176
    cy = H / 2
    TIP = 572                      # mũi tên 1x ≈ 286
    A, tx, ty = arrow_scaled(360)
    A = np.pad(A, ((40, 40), (40, 40), (0, 0)))
    tx, ty = tx + 40, ty + 40
    ah, aw = A.shape[:2]
    ax, ay = TIP - tx, cy - ty
    tail = ax + 40 + 16
    halo = outline_glow(A, 7, GOLD3, 1.4) + outline_glow(A, 16, GREEN, 1.2)
    rng = np.random.default_rng(7)
    sparks = rng.uniform(0, 1, (46, 4))
    twinkle = rng.uniform(0, 1, (12, 3))
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    PER = 192                      # chu kỳ vân vệt (2x); dịch 48 px/frame -> 8 frame = 2 chu kỳ
    frames = []
    for f in range(N):
        ph = f / N
        P = np.zeros((H, W, 4))
        # ---- vệt sao chổi phía sau (cuộn sang trái, lặp liền)
        Lt = np.zeros((H, W, 3))
        T0 = tail + 90
        xr = np.clip((T0 - xx) / T0, 0, 1)                      # 0 ở đuôi tên, 1 ở mép trái
        start = np.clip((T0 + 120 - xx) / 120, 0, 1)
        wid = 22 + 60 * xr
        s = xx + f * 48
        cone = np.exp(-((yy - cy) / wid) ** 2) * start * (1 - xr) ** 0.9
        Lt += cone[..., None] * (GREEN * 0.7 + GOLD * 0.25)[None, None]
        for j, (off, amp, kk, col) in enumerate(((-0.55, 10, 0.8, GOLD3), (0.0, 6, 1.0, MINT), (0.5, 12, 0.8, LGREEN),
                                                  (-0.25, 14, 0.6, GREEN), (0.3, 9, 0.6, GOLD))):
            yc = cy + off * wid * 0.9 + amp * np.sin(TAU * s / PER + j * 1.3) * (0.3 + xr)
            band = np.exp(-((yy - yc) / (3.0 + 4 * xr)) ** 2)
            mod = 0.55 + 0.45 * np.sin(TAU * s / (PER / 2) + j * 2.1) * np.sin(TAU * s / PER + j)
            Lt += (band * np.clip(mod, 0, 1) * start * (1 - xr) ** 0.9 * kk * 1.4)[..., None] * col[None, None]
        light_over(P, Lt, 0.75, 1.2)
        # ---- hào quang sau mũi tên (nhấp nháy)
        pulse = 1 + 0.18 * math.sin(TAU * ph * 2)
        Lh = np.zeros((H, W, 3))
        blit_add(Lh, halo, ax, ay, 0.8 * pulse)
        # ---- dải xoắn năng lượng: 2 sợi (lục, vàng) quấn thân, sóng chạy từ mũi về đuôi
        lam = 120.0
        xs_ = np.arange(int(tail - 40), int(TIP - 28), 2.0)
        Lf = np.zeros((H, W, 3))
        for strand, (col, phs) in enumerate(((LGREEN, 0.0), (GOLD3, math.pi))):
            for x in xs_:
                u = (x - tail) / (TIP - tail)
                amp = 22 + 22 * np.clip(u, 0, 1) ** 1.5
                th = TAU * (x + f * lam / N * 2) / lam + phs        # 2 bước sóng / vòng lặp
                y = cy + amp * math.sin(th)
                depth = math.cos(th)
                fade = np.clip((x - tail + 40) / 70, 0, 1)
                k = (0.55 + 0.45 * depth) * fade
                tgt = Lf if depth > 0 else Lh
                add_dot(tgt, x, y, 3.0 + 1.3 * depth, col, 0.75 * k)
                if depth > 0.6:
                    add_dot(tgt, x, y, 1.6, MINT, 0.5 * k)
        light_over(P, Lh, 0.75)
        # ---- mũi tên đặc
        blit_over(P, A, ax, ay)
        # ánh vàng chạy dọc thân tên (lấp lánh di chuyển)
        Ls = np.zeros((H, W, 3))
        for j in range(3):
            gx = TIP - 30 - ((f / N + j / 3) % 1.0) * (TIP - tail - 30)
            add_dot(Ls, gx, cy, 7, GOLD2, 0.8)
            add_star(Ls, gx, cy, 18, GOLD2, 0.5, 4, 0.0)
        Lf += Ls
        # ---- lóe mũi: sao xoay + tia nhấp nháy + vòng xung kích hình nón trôi về sau
        n = 120
        yy2, xx2 = np.mgrid[-n:n + 1, -n:n + 1].astype(float)
        ang = np.arctan2(yy2, xx2)
        d = np.hypot(xx2, yy2)
        rot = TAU / 12 * ph
        flick = 0.8 + 0.2 * math.cos(TAU * ph * 4)
        rays = np.abs(np.cos((ang - rot) * 6)) ** 40 * (0.6 + 0.4 * math.sin(TAU * ph * 2)) + \
            0.7 * np.abs(np.cos((ang + rot * 2) * 4 + 0.6)) ** 60 * (0.6 - 0.4 * math.sin(TAU * ph * 2))
        Rf = (rays * np.exp(-d / (60 * flick)) * np.clip(d / 10, 0, 1) * np.clip((n - d) / 30, 0, 1))[..., None]
        blit_add(Lf, Rf * (GOLD * 0.9 + GREEN * 0.2)[None, None], TIP - 8 - n, cy - n, 1.0)
        add_dot(Lf, TIP - 6, cy, 9 * flick, MINT, 0.9)
        add_star(Lf, TIP - 6, cy, 40 + 14 * math.sin(TAU * ph * 2), GOLD2, 0.9, 4, TAU / 16 * ph)
        for q0 in (0.0, 0.5):                       # vòng xung kích (nón) sinh ở mũi, trôi về sau
            q = (ph * 2 + q0 * 2) % 1.0 if False else (ph + q0) % 1.0
            rx = TIP - 30 - q * 200
            rr = 18 + 46 * q
            ring = np.zeros((H, W, 3))
            x0, x1 = int(max(0, rx - 30)), int(min(W, rx + 30))
            sub_y, sub_x = yy[:, x0:x1], xx[:, x0:x1]
            dd = np.hypot((sub_x - rx) / 0.32, sub_y - cy)
            g = np.exp(-((dd - rr) / 3.0) ** 2) * (sub_x <= rx + 2)
            ring[:, x0:x1] = g[..., None] * GOLD2[None, None]
            Lf += ring * 0.85 * (1 - q) ** 1.2
        # ---- tia lửa trôi về sau (lặp)
        for u, v, c, sz in sparks:
            x = TIP - 40 - ((u * 560 + ph * 560) % 560)
            spread = (TIP - x) / 560
            y = cy + (v - 0.5) * (40 + 140 * spread)
            k = np.clip((x - 16) / 90, 0, 1) * (0.6 + 0.4 * math.sin(TAU * (ph * 2 + u)))
            col = GOLD2 if c > 0.6 else (GOLD3 if c > 0.3 else LGREEN)
            add_dot(Lf, x, y, 1.8 + 1.4 * sz, col, k)
            add_dot(Lf, x + 7, y, 1.2 + sz, col, 0.4 * k)
        for u, v, p in twinkle:
            a = max(0.0, math.sin(TAU * (ph + p)))
            add_star(Lf, TIP - 150 + u * 200, cy + (v - 0.5) * 150, 8 + 12 * a, GOLD2, a, 4, 0.0)
        light_over(P, Lf, 0.72)
        frames.append(edge_fade(P, 14))
    return frames, (W // 2, H // 2), 16


# ================================================================ k_4: nổ — tên trời
def crack_lines(cx, cy, n, R, sq, seed):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        th = TAU * i / n + rng.uniform(-0.25, 0.25)
        pts = [(0.0, 0.0)]
        r = 0
        a = th
        while r < R:
            r += rng.uniform(14, 26)
            a += rng.uniform(-0.35, 0.35)
            pts.append((math.cos(a) * r, math.sin(a) * r * sq))
        out.append(pts)
    return out


def draw_poly(L, pts, cx, cy, upto, width, color, k):
    """Vẽ đường gấp khúc (đến tỉ lệ upto 0..1 theo số đoạn)."""
    m = max(1, int(round(upto * (len(pts) - 1))))
    for (x0, y0), (x1, y1) in zip(pts[:m], pts[1:m + 1]):
        seg = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2))
        for t in np.linspace(0, 1, seg):
            add_dot(L, cx + x0 + (x1 - x0) * t, cy + y0 + (y1 - y0) * t, width, color, k)


def fx_thien_tien_no():
    W, H, N = 896, 1280, 16        # 1x 448x640, tâm ô = chân mục tiêu
    cx, cy = W / 2, H / 2
    SQ = 0.45
    R = 200                        # bán kính mưa tên (1x 100)
    rng = np.random.default_rng(33)
    # ---- mũi tên lớn
    B, bx, by = arrow_down(400)
    Bhalo = outline_glow(B, 9, GOLD3, 1.3) + outline_glow(B, 20, GREEN, 1.0)
    # ---- mưa tên
    pts = []
    while len(pts) < 24:
        r = math.sqrt(rng.uniform(0.08, 1.0))
        th = rng.uniform(0, TAU)
        pts.append((math.cos(th) * r * R, math.sin(th) * r * R * SQ))
    land = np.sort(rng.uniform(3.4, 10.4, len(pts)))
    rng.shuffle(land)
    tilts = rng.uniform(-7, 7, len(pts))
    lens = rng.uniform(160, 200, len(pts))
    rain = []
    for i in range(len(pts)):
        P_, tx_, ty_ = arrow_down(int(lens[i]), tilts[i])
        rain.append((P_, tx_, ty_, outline_glow(P_, 6, GOLD3, 1.2)))
    FALL_T = 1.15                  # số frame rơi
    FALL_D = 760                   # quãng rơi (2x)
    cracks = crack_lines(cx, cy, 9, 230, SQ, 4)
    rise = rng.uniform(0, 1, (90, 4))
    frames = []
    for f in range(N):
        P = np.zeros((H, W, 4))
        Lg = np.zeros((H, W, 3))
        # ================= mặt đất: vòng phù văn, vết nứt, sóng xung kích
        if 2 <= f <= 14:
            g = min(1.0, 0.3 + 0.7 * (f - 2) / 3)
            bright = {2: 0.6, 3: 0.9, 4: 1.25, 5: 1.4, 6: 1.15}.get(f, 1.0) * (1 - max(0, f - 10) / 4.5)
            ru = rune_ground(235 * g, -14 * f, SQ)
            blit_add(Lg, ru, cx - ru.shape[1] / 2, cy - ru.shape[0] / 2, bright)
            ell_ring(Lg, cx, cy, 240 * g, SQ, 5, GOLD, 0.7 * bright)
            if f in (4, 5, 6):                 # vòng phù văn bừng: vòng sáng chạy ra
                q = (f - 4) / 2
                ell_ring(Lg, cx, cy, 120 + 150 * q, SQ, 12, GOLD2, 0.8 * (1 - q * 0.7))
        if 1 <= f <= 13:
            q = min(1.0, (f - 1) / 2.0)
            kk = 1.0 if f < 9 else max(0.0, 1 - (f - 9) / 4)
            for c in cracks:
                draw_poly(Lg, c, cx, cy, q, 3.2, GOLD3, 0.75 * kk)
                draw_poly(Lg, c, cx, cy, q, 1.6, GOLD2, 0.8 * kk)
        for t0, sp, wd, col, kk in ((1, 70, 9, GOLD2, 1.0), (2.2, 60, 7, LGREEN, 0.8), (5, 55, 6, GOLD3, 0.6)):
            q = (f - t0) / 5.0
            if 0 <= q <= 1:
                ell_ring(Lg, cx, cy, 40 + sp * 5 * q, SQ, wd * (1 + q), col, kk * (1 - q) ** 1.3, fill=0.25 * (1 - q))
        if 1 <= f <= 3:                         # hố sáng tại điểm cắm
            ell_ring(Lg, cx, cy, 10, SQ, 60 - 12 * f, GOLD2, 1.2 - 0.3 * f)
        light_over(P, Lg, 0.75)

        # ================= cột sáng từ trời (f2-10)
        Lp = np.zeros((H, W, 3))
        wcol = {2: 50, 3: 130, 4: 190, 5: 175, 6: 160, 7: 150, 8: 120, 9: 75, 10: 30}.get(f, 0)
        if wcol:
            yy = np.arange(0, int(cy + 30))[:, None].astype(float)
            xx = np.arange(int(cx - 260), int(cx + 260))[None, :].astype(float)
            pul = 1 + 0.12 * math.sin(f * 2.1)
            body = np.exp(-((xx - cx) / (wcol * 0.5 * pul)) ** 2)
            core = np.exp(-((xx - cx) / (wcol * 0.16)) ** 2)
            # vân sáng chạy xuống
            flow = 0.7 + 0.3 * np.sin((yy - f * 90) / 38 + np.sin(xx / 17)) * np.sin((xx - cx) / 9 + f)
            vfade = np.clip((cy + 20 - yy) / 40, 0, 1)
            col = body[..., None] * flow[..., None] * (GREEN * 0.5 + GOLD * 0.55)[None, None] + core[..., None] * GOLD2[None, None] * 1.0
            Lp[0:int(cy + 30), int(cx - 260):int(cx + 260)] += col * vfade[..., None]
            ell_ring(Lp, cx, cy, wcol * 0.7, SQ, wcol * 0.5, GOLD2, 0.7)
            light_over(P, Lp, 0.85, 0.9)

        # ================= vật đặc: tên lớn + mưa tên, sắp theo y
        items = []
        Lfront = np.zeros((H, W, 3))
        # tên lớn: f0 đang lao xuống, f1+ đã cắm
        if f == 0:
            items.append((cy, B, cx - bx, cy - 150 - by, 1.0, Bhalo))
            sl = np.zeros((420, 40, 3))
            prof = np.exp(-((np.arange(40) - 19.5) / 7) ** 2)[None, :] * np.linspace(0, 1, 420)[:, None]
            sl[:] = prof[..., None] * GOLD2[None, None]
            blit_add(Lfront, sl, cx - 20, cy - 150 - by - 420 + 40, 0.9)
        else:
            dis = max(0.0, (f - 10.5) / 3.5)
            Bd, edge = dissolve(B, dis, 5)
            if dis < 1:
                items.append((cy, Bd, cx - bx, cy - by + 26, 1.0, Bhalo * (1 - dis) * (1.0 if f < 9 else 0.7)))
                if edge is not None:
                    blit_add(Lfront, edge, cx - bx, cy - by + 26, 1.2)
        for i, (px_, py_) in enumerate(pts):
            Pa, tx_, ty_, halo = rain[i]
            px, py = cx + px_, cy + py_
            t = f - land[i]
            if t < -FALL_T:
                continue
            if t < 0:                          # đang rơi: tên + vệt vàng phía trên
                k = (t + FALL_T) / FALL_T
                yoff = (1 - k) * FALL_D
                xoff = -math.tan(math.radians(tilts[i])) * yoff
                ax, ay = px + xoff, py - yoff
                items.append((py, Pa, ax - tx_, ay - ty_ + 14, 1.0, halo))
                ln = 320
                sl = np.zeros((ln, 30, 3))
                prof = np.exp(-((np.arange(30) - 14.5) / 5.5) ** 2)[None, :] * np.linspace(0, 1, ln)[:, None] ** 1.5
                sl[:] = prof[..., None] * GOLD3[None, None]
                blit_add(Lfront, sl, ax - 15, ay - ty_ - ln + 40, 1.2)
            else:                              # đã cắm (lún 14 px) -> tan
                dis = max(0.0, (f - (11.0 + (i % 4) * 0.5)) / 2.5)
                Pd, edge = dissolve(Pa, dis, 100 + i)
                if dis < 1:
                    items.append((py, Pd, px - tx_, py - ty_ + 16, 1.0, halo * 0.6 * (1 - dis)))
                    if edge is not None:
                        blit_add(Lfront, edge, px - tx_, py - ty_ + 16, 1.2)
                if t < 2.2:                    # chạm đất lóe vàng
                    q = t / 2.2
                    add_star(Lfront, px, py, 46 * (1 - q) + 12, GOLD2, 1.0 - q, 4, 0.0, 30)
                    ell_ring(Lfront, px, py, 10 + 34 * q, SQ, 4, GOLD3, 0.9 * (1 - q), fill=0.5 * (1 - q))
                    add_dot(Lfront, px, py - 6, 10 * (1 - q) + 3, MINT, 0.9 * (1 - q))
        items.sort(key=lambda it: it[0])
        for _, Pi, x, y, k, halo in items:
            if halo is not None:
                Lh = np.zeros((H, W, 3))
                blit_add(Lh, halo, x, y, 0.75)
                light_over(P, Lh, 0.8)
            blit_over(P, Pi, x, y, k)

        # ================= chớp va chạm (f0-3)
        if f == 0:
            add_dot(Lfront, cx, cy, 24, GOLD2, 0.6)
        if 1 <= f <= 3:
            q = (f - 1) / 3
            add_star(Lfront, cx, cy - 10, 260 * (1 - q * 0.6), GOLD2, 1.0 - q * 0.5, 8, 0.15, 36)
            add_dot(Lfront, cx, cy - 10, 70 * (1 - q * 0.5), MINT, 1.0 - q * 0.6)
            for j in range(14):                # mảnh sáng bắn ra
                th = TAU * j / 14 + 0.2
                rr = 60 + 120 * (f - 0.5)
                add_dot(Lfront, cx + math.cos(th) * rr, cy - 10 + math.sin(th) * rr * 0.6 - 30 * (f - 1), 3.5, GOLD3, 1 - q)
        # ================= hạt sáng bay lên (tan rã, f9-15)
        for u, v, c, s in rise:
            t0 = 9.0 + u * 4.5
            q = (f - t0) / 3.2
            if not (0 <= q <= 1):
                continue
            r = math.sqrt(v) * R * 1.05
            th = s * TAU
            x = cx + math.cos(th) * r + math.sin(q * 5 + s * 9) * 10
            y = cy + math.sin(th) * r * SQ - 30 - q * (200 + 160 * c)
            k = math.sin(math.pi * min(1, q * 1.4 + 0.15)) * 0.9
            add_dot(Lfront, x, y, 3.4 + 2.0 * c, GOLD2 if c > 0.4 else LGREEN, k * 1.2)
            if c > 0.75:
                add_star(Lfront, x, y, 10, GOLD2, k * 0.7)
        light_over(P, Lfront, 0.72)
        frames.append(edge_fade(P, 14, top=150))
    return frames, (W // 2, H // 2), 16


EFFECTS = {"fx_thien_tien_tu": fx_thien_tien_tu, "fx_xuyen_van": fx_xuyen_van, "fx_thien_tien_no": fx_thien_tien_no}


# ================================================================ xuất
def export(name):
    frames, _, fps = EFFECTS[name]()
    out2 = [prem_to_rgba(F) for F in frames]
    out1 = [prem_to_rgba(down2(F)) for F in frames]
    s2 = np.concatenate(out2, 1)
    s1 = np.concatenate(out1, 1)
    Image.fromarray(s2, "RGBA").save(OUT / f"{name}@2x.png")
    Image.fromarray(s1, "RGBA").save(OUT / f"{name}.png")
    h, w = out1[0].shape[:2]
    meta = {"cell": [w, h], "frames": len(frames), "fps": fps}
    al = [o[..., 3] / 255 for o in out1]
    edge = max(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) for a in al)
    cols = s1[s1[..., 3] > 0][:, :3].astype(float)
    purple = int((np.abs(cols - PURPLE).sum(1) < 60).sum()) if len(cols) else 0
    chk = {"size": list(s1.shape[1::-1]), "edge_alpha_max": round(float(edge) * 255),
           "mean_alpha": [round(float(a.mean()), 3) for a in al],
           "purple_px": purple, "n_colors": int(len({tuple(c) for c in cols.astype(int)}))}
    print(name, meta, chk)
    return meta, out1, chk


# ================================================================ preview
def grass(w, h):
    g = Image.open(CLIENT / "terrain_grass.png").convert("RGB")
    bg = Image.new("RGB", (w, h))
    for y in range(0, h, g.height):
        for x in range(0, w, g.width):
            bg.paste(g, (x, y))
    return bg


HERO = Image.open(CLIENT / "hero_cung_nam_p1_down.png").convert("RGBA").crop((0, 0, 128, 128))
MON = Image.open(CLIENT / "mon_bao_den_ba_thuc_down.png").convert("RGBA").crop((0, 0, 128, 128))


def put(im, fr, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    """Vẽ frame (RGBA uint8) blend thường, tâm ô tại (cx,cy)."""
    s = Image.fromarray(fr, "RGBA")
    if scale != 1.0:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BILINEAR)
    if rot:
        s = s.rotate(rot, expand=True, resample=Image.BILINEAR)
    if alpha < 1:
        a = np.asarray(s, float)
        a[..., 3] *= alpha
        s = Image.fromarray(a.astype(np.uint8), "RGBA")
    layer = Image.new("RGBA", im.size)
    layer.paste(s, (int(round(cx - s.width / 2)), int(round(cy - s.height / 2))))
    im.alpha_composite(layer)


def single_preview(name, out1, fps):
    h, w = out1[0].shape[:2]
    imgs = []
    for i, fr in enumerate(out1):
        if name == "fx_thien_tien_tu":
            im = grass(300, 300).convert("RGBA")
            im.alpha_composite(HERO, (150 - 64, 210 - 120))
            put(im, fr, 150, 210 - 48)
        elif name == "fx_xuyen_van":
            im = grass(520, 220).convert("RGBA")
            im.alpha_composite(HERO, (70 - 64, 160 - 120))
            put(im, fr, 70 + 40 + w / 2 + i * 6, 160 - 48)
        else:
            im = grass(520, 560).convert("RGBA")
            im.alpha_composite(MON, (260 - 64, 380 - 120))
            put(im, fr, 260, 380)
        imgs.append(im.convert("RGB"))
    seq = imgs * (3 if len(imgs) <= 8 else 1)
    seq[0].save(PRE / f"{name}.gif", save_all=True, append_images=seq[1:], duration=int(1000 / fps), loop=0)
    strip = Image.new("RGB", (sum(i.width for i in imgs[:8]), imgs[0].height * ((len(imgs) + 7) // 8)))
    for i, im in enumerate(imgs):
        strip.paste(im, ((i % 8) * im.width, (i // 8) * im.height))
    strip.save(PRE / f"{name}_strip.png")
    return imgs


def chain_preview():
    """tụ lực (0,35 s) -> đạn bay 260 px (arc 0, xoay theo hướng, 0,6→1 trong 15% đầu, 2 bóng mờ) -> nổ ở chân quái."""
    def load(n):
        s = np.asarray(Image.open(OUT / f"{n}.png").convert("RGBA"))
        meta = json.loads((HERE / "sprites_entries.json").read_text())[n]
        w, h = meta["cell"]
        return [s[:, i * w:(i + 1) * w] for i in range(meta["frames"])]
    tu, xv, no = load("fx_thien_tien_tu"), load("fx_xuyen_van"), load("fx_thien_tien_no")
    W, H = 640, 520
    hx, hy = 110, 400              # chân hero
    mx, my = hx + 260, hy          # chân quái
    fps = 16
    launch = 0.35
    fly_t = 0.40
    t_hit = launch + fly_t
    total = t_hit + 1.0 + 0.25
    imgs = []
    bg = grass(W, H).convert("RGBA")
    for fi in range(int(total * fps)):
        t = fi / fps
        im = bg.copy()
        im.alpha_composite(HERO, (hx - 64, hy - 120))
        if t < t_hit:
            im.alpha_composite(MON, (mx - 64, my - 120))
        else:
            k = 1.0 if t < t_hit + 0.3 else 1.0
            im.alpha_composite(MON, (mx - 64, my - 120))
        # tụ lực
        ti = int(t * fps)
        if ti < len(tu):
            put(im, tu[ti], hx, hy - 48)
        # đạn
        if launch <= t < t_hit:
            for gi, (lag, ga) in enumerate(((2, 0.25), (1, 0.45), (0, 1.0))):
                tt = t - lag / fps
                if tt < launch:
                    continue
                p = (tt - launch) / fly_t
                x = (hx + 20) + (mx - hx - 20) * p
                y = (hy - 48)
                sc = 0.6 + 0.4 * min(1, p / 0.15)
                fr = xv[int((tt - launch) * fps) % len(xv)]
                put(im, fr, x, y, sc, 0.0, ga)
        # nổ
        if t >= t_hit:
            ni = int((t - t_hit) * fps)
            if ni < len(no):
                put(im, no[ni], mx, my)
        imgs.append(im.convert("RGB"))
    imgs[0].save(PRE / "chain.gif", save_all=True, append_images=imgs[1:], duration=int(1000 / fps), loop=0)
    cols = 8
    th = [im.resize((W // 2, H // 2)) for im in imgs]
    strip = Image.new("RGB", (cols * W // 2, ((len(th) + cols - 1) // cols) * H // 2))
    for i, im in enumerate(th):
        strip.paste(im, ((i % cols) * W // 2, (i // cols) * H // 2))
    strip.save(PRE / "chain_strip.png")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    names = args or list(EFFECTS)
    entries_p = HERE / "sprites_entries.json"
    entries = json.loads(entries_p.read_text()) if entries_p.exists() else {}
    checks_p = PRE / "checks.json"
    checks = json.loads(checks_p.read_text()) if checks_p.exists() else {}
    for n in names:
        meta, out1, chk = export(n)
        entries[n] = meta
        checks[n] = chk
        entries_p.write_text(json.dumps(entries, indent=1, ensure_ascii=False))
        imgs = single_preview(n, out1, meta["fps"])
        pk = {"fx_thien_tien_tu": 5, "fx_xuyen_van": 0, "fx_thien_tien_no": 6}[n]
        imgs[pk].save(PRE / f"{n}_peak.png")
    checks_p.write_text(json.dumps(checks, indent=1))
    if all((OUT / f"{n}.png").exists() for n in EFFECTS):
        chain_preview()
        ps = [Image.open(PRE / f"{n}_peak.png") for n in EFFECTS]
        c = Image.new("RGB", (sum(p.width for p in ps), max(p.height for p in ps)), (20, 20, 20))
        x = 0
        for p in ps:
            c.paste(p, (x, 0))
            x += p.width
        c.save(PRE / "contact.png")


if __name__ == "__main__":
    main()
