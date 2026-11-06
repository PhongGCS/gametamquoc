"""
art/vfx2/muu/tools/lib.py — nền dựng VFX Băng Long từ ảnh gốc Meshy + hạt procedural.

Canvas làm việc ở 2x, RGBA premultiplied (float 0..1). Xuất: thu 2x -> 1x, ép màu về dải băng 10 bậc
(+ 3 màu hồi máu cho fx_hoi_xuan), mờ mép ô về 0.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
BR = HERE.parent                      # art/vfx2/muu
SRC = BR / "source"
ROOT = BR.parents[2]                  # server-hero-tam-quoc
SPR = ROOT / "client/assets/sprites"

# dải băng: sâu -> viền #3A6EA5 -> chính #8FD3FF -> lõi #FFFFFF (không tím)
ICE = ["16294A", "1F3B66", "2A5285", "3A6EA5", "4F8CC4", "66AEE3", "8FD3FF", "B4E2FF", "D6F0FF", "FFFFFF"]
HEAL = ["2E8B57", "7EE07E", "F0FFE0"]


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


ICE_RGB = np.array([rgb(h) for h in ICE])
HEAL_RGB = np.array([rgb(h) for h in HEAL])


def ice(level):
    """màu băng theo mức 0..1 (nội suy trên dải)."""
    t = np.clip(level, 0, 1) * (len(ICE) - 1)
    i = int(min(len(ICE) - 2, math.floor(t)))
    f = t - i
    return ICE_RGB[i] * (1 - f) + ICE_RGB[i + 1] * f


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ ảnh gốc -> RGBA premult
def extract(img_rgb, normal=False, lo=14, gamma=1.0):
    """Tách alpha theo độ sáng trên nền đen. Trả premult RGBA float."""
    a = np.asarray(img_rgb, float)[..., :3] / 255
    m = a.max(2)
    al = np.clip((m - lo / 255) / (1 - lo / 255), 0, 1)
    col = a / np.maximum(m, 1e-4)[..., None]               # màu đầy độ sáng
    col = col * np.clip(m / np.maximum(al, 1e-4), 0, 1)[..., None] if not normal else col * np.clip(0.55 + 0.45 * m, 0, 1)[..., None]
    if normal:
        al = np.clip(al, 0, 1) ** 0.6                      # đặc hơn khi blend thường
    al = al ** gamma
    out = np.zeros(a.shape[:2] + (4,))
    out[..., :3] = col * al[..., None]
    out[..., 3] = al
    return out


def load(name, box=None, normal=False, **kw):
    im = Image.open(SRC / name).convert("RGB")
    if box:
        im = im.crop(box)
    return extract(im, normal=normal, **kw)


def resize(p, scale):
    h, w = p.shape[:2]
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    out = np.zeros((nh, nw, 4))
    for c in range(4):
        out[..., c] = np.asarray(Image.fromarray(p[..., c].astype(np.float32), "F").resize((nw, nh), Image.LANCZOS))
    return np.clip(out, 0, 1)


def trim(p, thr=0.01, pad=2):
    ys, xs = np.where(p[..., 3] > thr)
    return p[max(0, ys.min() - pad):ys.max() + pad + 1, max(0, xs.min() - pad):xs.max() + pad + 1]


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, ss=2):
        self.w, self.h, self.ss = w, h, ss
        self.p = np.zeros((h * ss, w * ss, 4))

    def over(self, layer, mul=1.0):
        layer = layer * mul
        self.p = layer + self.p * (1 - layer[..., 3:4])

    def add_layer(self, layer, mul=1.0):
        self.p = np.clip(self.p + layer * mul, 0, 1)

    def blank(self):
        return np.zeros_like(self.p)

    # --- dán ảnh premult: tâm ảnh tại (cx, cy) toạ độ 1x, xoay ang (rad, theo chiều kim đồng hồ màn hình), scale
    def paste(self, img, cx, cy, ang=0.0, scale=1.0, alpha=1.0, sx=None, sy=None, pivot=None, layer=None):
        s = self.ss
        H, W = self.p.shape[:2]
        h, w = img.shape[:2]
        sx = scale if sx is None else sx
        sy = scale if sy is None else sy
        px, py = (w / 2, h / 2) if pivot is None else pivot
        c, si = math.cos(ang), math.sin(ang)
        # khung bao
        corners = np.array([[0, 0], [w, 0], [0, h], [w, h]], float) - [px, py]
        corners[:, 0] *= sx
        corners[:, 1] *= sy
        rx = corners[:, 0] * c - corners[:, 1] * si
        ry = corners[:, 0] * si + corners[:, 1] * c
        X, Y = cx * s, cy * s
        x0, x1 = int(max(0, math.floor(X + rx.min()) - 2)), int(min(W, math.ceil(X + rx.max()) + 2))
        y0, y1 = int(max(0, math.floor(Y + ry.min()) - 2)), int(min(H, math.ceil(Y + ry.max()) + 2))
        if x0 >= x1 or y0 >= y1 or alpha <= 0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        dx, dy = xx + 0.5 - X, yy + 0.5 - Y
        u = (dx * c + dy * si) / sx + px - 0.5
        v = (-dx * si + dy * c) / sy + py - 0.5
        lay = np.zeros((y1 - y0, x1 - x0, 4))
        for ch in range(4):
            lay[..., ch] = ndimage.map_coordinates(img[..., ch], [v, u], order=1, mode="constant", cval=0)
        lay = np.clip(lay * alpha, 0, 1)
        tgt = self.p if layer is None else layer
        reg = tgt[y0:y1, x0:x1]
        tgt[y0:y1, x0:x1] = lay + reg * (1 - lay[..., 3:4])

    # --- đốm sáng tròn mềm
    def blob(self, cx, cy, r, color, alpha, ry=None, hard=0.0, layer=None):
        s = self.ss
        ry = r if ry is None else ry
        tgt = self.p if layer is None else layer
        H, W = tgt.shape[:2]
        x0, x1 = int(max(0, (cx - r * 2.2) * s)), int(min(W, (cx + r * 2.2) * s + 1))
        y0, y1 = int(max(0, (cy - ry * 2.2) * s)), int(min(H, (cy + ry * 2.2) * s + 1))
        if x0 >= x1 or y0 >= y1 or alpha <= 0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        d = np.sqrt(((xx + .5) / s - cx) ** 2 / r ** 2 + ((yy + .5) / s - cy) ** 2 / ry ** 2)
        if hard > 0:
            a = np.clip((1 - d) / max(1e-3, 1 - hard), 0, 1)
        else:
            a = np.exp(-d * d * 2.2)
        a = a * alpha
        lay = np.zeros(a.shape + (4,))
        lay[..., :3] = np.asarray(color)[None, None] * a[..., None]
        lay[..., 3] = a
        reg = tgt[y0:y1, x0:x1]
        tgt[y0:y1, x0:x1] = lay + reg * (1 - a[..., None])

    # --- mảnh băng (hình thoi nhọn), dài L rộng Wd, góc ang
    def shard(self, cx, cy, L, Wd, ang, alpha=1.0, light=0.8, layer=None):
        s = self.ss
        tgt = self.p if layer is None else layer
        H, W = tgt.shape[:2]
        R = L * 0.6 + 2
        x0, x1 = int(max(0, (cx - R) * s)), int(min(W, (cx + R) * s + 1))
        y0, y1 = int(max(0, (cy - R) * s)), int(min(H, (cy + R) * s + 1))
        if x0 >= x1 or y0 >= y1 or alpha <= 0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        dx, dy = (xx + .5) / s - cx, (yy + .5) / s - cy
        c, si = math.cos(ang), math.sin(ang)
        u = dx * c + dy * si
        v = -dx * si + dy * c
        d = np.abs(u) / (L / 2) + np.abs(v) / (Wd / 2)
        a = np.clip((1 - d) * L * s * 0.5, 0, 1) * alpha
        # mặt sáng / tối theo phía của v
        lv = np.where(v < 0, light, light * 0.55) + 0.25 * (1 - d)
        col = np.stack([np.interp(lv, np.linspace(0, 1, len(ICE)), ICE_RGB[:, k]) for k in range(3)], -1)
        lay = np.zeros(a.shape + (4,))
        lay[..., :3] = col * a[..., None]
        lay[..., 3] = a
        reg = tgt[y0:y1, x0:x1]
        tgt[y0:y1, x0:x1] = lay + reg * (1 - a[..., None])

    # --- tia sáng 4 cánh
    def star(self, cx, cy, r, alpha, color=None, layer=None):
        color = ICE_RGB[-1] if color is None else color
        s = self.ss
        tgt = self.p if layer is None else layer
        H, W = tgt.shape[:2]
        x0, x1 = int(max(0, (cx - r) * s)), int(min(W, (cx + r) * s + 1))
        y0, y1 = int(max(0, (cy - r) * s)), int(min(H, (cy + r) * s + 1))
        if x0 >= x1 or y0 >= y1 or alpha <= 0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        dx, dy = np.abs((xx + .5) / s - cx), np.abs((yy + .5) / s - cy)
        a = np.maximum(np.clip(1 - dx / r, 0, 1) * np.clip(1 - dy * 2.2, 0, 1),
                       np.clip(1 - dy / r, 0, 1) * np.clip(1 - dx * 2.2, 0, 1))
        a = np.maximum(a, np.exp(-(dx * dx + dy * dy) / (0.12 * r * r)) * 0.8) * alpha
        lay = np.zeros(a.shape + (4,))
        lay[..., :3] = np.asarray(color)[None, None] * a[..., None]
        lay[..., 3] = a
        reg = tgt[y0:y1, x0:x1]
        tgt[y0:y1, x0:x1] = lay + reg * (1 - a[..., None])

    # --- bông tuyết 6 cánh
    def flake(self, cx, cy, r, ang, alpha, layer=None):
        for k in range(6):
            a = ang + k * math.pi / 3
            ex, ey = cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5
            self.shard(ex, ey, r, max(1.4, r * 0.18), a, alpha, light=0.95, layer=layer)
            bx, by = cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62
            for sg in (-1, 1):
                b = a + sg * 0.8
                self.shard(bx + math.cos(b) * r * 0.14, by + math.sin(b) * r * 0.14, r * 0.32, max(1.1, r * 0.1), b, alpha * 0.9, light=0.95, layer=layer)
        self.blob(cx, cy, r * 0.25, ICE_RGB[-1], alpha, layer=layer)

    def glow(self, sigma, strength, color=None):
        """quầng sáng: làm mờ alpha, phủ dưới."""
        color = ICE_RGB[6] if color is None else color
        a = ndimage.gaussian_filter(self.p[..., 3], sigma * self.ss) * strength
        a = np.clip(a, 0, 1)
        lay = np.zeros_like(self.p)
        lay[..., :3] = np.asarray(color) * a[..., None]
        lay[..., 3] = a
        self.p = self.p + lay * (1 - self.p[..., 3:4])


# ------------------------------------------------------------------ đường cong + uốn rồng
class Path2:
    def __init__(self, pts, n=400):
        pts = np.asarray(pts, float)
        # Catmull-Rom
        P = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
        out = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for t in np.linspace(0, 1, n // (len(pts) - 1), endpoint=False):
                t2, t3 = t * t, t * t * t
                out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
        out.append(pts[-1])
        self.pts = np.array(out)
        seg = np.linalg.norm(np.diff(self.pts, axis=0), axis=1)
        self.s = np.concatenate([[0], np.cumsum(seg)])
        self.L = self.s[-1]
        self.t0 = (self.pts[1] - self.pts[0]) / max(1e-6, seg[0])
        self.t1 = (self.pts[-1] - self.pts[-2]) / max(1e-6, seg[-1])

    def at(self, s):
        s = np.asarray(s, float)
        x = np.interp(s, self.s, self.pts[:, 0])
        y = np.interp(s, self.s, self.pts[:, 1])
        lo, hi = s < 0, s > self.L
        x = np.where(lo, self.pts[0, 0] + self.t0[0] * s, x)
        y = np.where(lo, self.pts[0, 1] + self.t0[1] * s, y)
        x = np.where(hi, self.pts[-1, 0] + self.t1[0] * (s - self.L), x)
        y = np.where(hi, self.pts[-1, 1] + self.t1[1] * (s - self.L), y)
        e = 1.0
        dx = np.interp(s + e, self.s, self.pts[:, 0]) - np.interp(s - e, self.s, self.pts[:, 0])
        dy = np.interp(s + e, self.s, self.pts[:, 1]) - np.interp(s - e, self.s, self.pts[:, 1])
        dx = np.where(lo, self.t0[0], np.where(hi, self.t1[0], dx))
        dy = np.where(lo, self.t0[1], np.where(hi, self.t1[1], dy))
        n = np.maximum(1e-6, np.hypot(dx, dy))
        return x, y, dx / n, dy / n


class Dragon:
    """Rồng nằm ngang (đầu phải) -> uốn theo Path2. Mẫu điểm ảnh rồi rải (splat) vào canvas 2x."""

    def __init__(self, img, length, ss=2, v0_frac=0.45, os=2.0, flip=False, straight=0.75):
        self.length = length
        h, w = img.shape[:2]
        sc = length * ss * os / w
        p = resize(img, sc)
        if flip:
            p = p[::-1]
        # đường tâm thân theo cột (làm thẳng bớt dáng chữ S của ảnh gốc; đầu giữ nguyên)
        a = p[..., 3] ** 2
        yy = np.arange(p.shape[0])[:, None]
        cs = a.sum(0)
        cen = np.where(cs > 1e-3, (a * yy).sum(0) / np.maximum(cs, 1e-6), np.nan)
        idx = np.arange(p.shape[1])
        ok = ~np.isnan(cen)
        cen = np.interp(idx, idx[ok], cen[ok])
        from scipy.ndimage import gaussian_filter1d
        cen = gaussian_filter1d(cen, p.shape[1] * 0.05)
        head = idx > p.shape[1] * 0.72
        ref = cen[int(p.shape[1] * 0.72)]
        shift = np.where(head, 0.0, (cen - ref)) * straight
        shift = shift - 0  # đầu làm mốc
        ys, xs = np.where(p[..., 3] > 0.004)
        self.u = xs / (p.shape[1]) * length                 # 0 = đuôi, length = đầu (toạ độ 1x)
        self.v = (ys - shift[xs] - ref) / (ss * os)
        self.c = p[ys, xs]
        self.ss, self.os = ss, os

    def render(self, cv, path, head_s, alpha=1.0, width=1.0, cut=None, cut_soft=8.0, wave=None, layer=None, cut_lo=None, lo_soft=60.0):
        """head_s: vị trí đầu trên đường (1x). cut: điểm ảnh có s > cut biến mất (lặn xuống đất)."""
        s = head_s - (self.length - self.u)
        v = self.v * width
        if wave is not None:
            v = v + wave(s, self.u)
        x, y, tx, ty = path.at(s)
        X = (x - ty * v) * cv.ss
        Y = (y + tx * v) * cv.ss
        c = self.c * alpha
        if cut is not None:
            c = c * smooth((cut - s) / cut_soft)[:, None]
        if cut_lo is not None:
            c = c * smooth((s - cut_lo) / lo_soft)[:, None]
        H, W = cv.p.shape[:2]
        acc = np.zeros((H, W, 4))
        wsum = np.zeros((H, W))
        X0, Y0 = np.floor(X - .5).astype(int), np.floor(Y - .5).astype(int)
        fx, fy = X - .5 - X0, Y - .5 - Y0
        for ox, oy, wt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            xi, yi = X0 + ox, Y0 + oy
            ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
            idx = yi[ok] * W + xi[ok]
            ww = wt[ok]
            for ch in range(4):
                np.add.at(acc[..., ch].reshape(-1), idx, c[ok, ch] * ww)
            np.add.at(wsum.reshape(-1), idx, ww)
        d = self.os ** 2
        lay = acc / np.maximum(wsum, d)[..., None]
        lay = np.clip(lay, 0, 1)
        tgt = cv.p if layer is None else layer
        tgt[:] = lay + tgt * (1 - lay[..., 3:4])
        return lay


# ------------------------------------------------------------------ xuất
def quantize(p1, heal=False):
    """p1: premult RGBA 1x. Ép RGB về dải băng (và màu hồi máu nếu heal)."""
    a = p1[..., 3]
    col = p1[..., :3] / np.maximum(a, 1e-5)[..., None]
    pal = np.vstack([ICE_RGB, HEAL_RGB]) if heal else ICE_RGB
    d = ((col[..., None, :] - pal[None, None]) ** 2).sum(-1)
    q = pal[d.argmin(-1)]
    return q, a


def edge_fade(a, px=6):
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(float)
    return a * smooth(d / px)


def finish(frames2x, cw, ch, heal=False, fade=6):
    """frames2x: list premult 2x. Trả (sheet1x uint8, sheet2x uint8)."""
    out1, out2 = [], []
    for p in frames2x:
        for scale, dst in ((2, out1), (1, out2)):
            if scale == 2:
                q = p.reshape(ch, 2, cw, 2, 4).mean((1, 3))
            else:
                q = p
            col, a = quantize(q, heal)
            a = edge_fade(a, fade * (2 if scale == 1 else 1))
            a8 = np.round(a * 255)
            a8[a8 < 3] = 0
            img = np.dstack([np.round(col * 255), a8]).astype(np.uint8)
            img[a8 == 0, :3] = 0
            dst.append(img)
    return np.hstack(out1), np.hstack(out2)


# ------------------------------------------------------------------ preview
def grass(w, h):
    g = Image.open(SPR / "terrain_grass.png").convert("RGB")
    bg = Image.new("RGB", (w, h))
    for y in range(0, h, g.height):
        for x in range(0, w, g.width):
            bg.paste(g, (x, y))
    return np.asarray(bg, float)


HERO = Image.open(SPR / "hero_muu_nam_p1_down.png").convert("RGBA").crop((0, 0, 128, 128))


def draw_fx(base, fr, cx, cy, mode):
    h, w = fr.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    H, W = base.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0, dx1, dy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    f = fr[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0].astype(float)
    a = f[..., 3:] / 255
    reg = base[dy0:dy1, dx0:dx1]
    if mode == "add":
        base[dy0:dy1, dx0:dx1] = np.clip(reg + f[..., :3] * a, 0, 255)
    else:
        base[dy0:dy1, dx0:dx1] = f[..., :3] * a + reg * (1 - a)


def hero(base, fx, fy):
    im = Image.fromarray(base.astype(np.uint8)).convert("RGBA")
    im.alpha_composite(HERO, (int(fx - 64), int(fy - 120)))
    return np.asarray(im.convert("RGB"), float)


def scene(fr, mode, anchor, w, h, fx, fy, ang=0.0):
    base = grass(w, h)
    if mode == "normal":                 # lớp ground nằm dưới nhân vật
        draw_fx(base, fr, fx, fy - (48 if anchor == "body" else 0), mode)
        base = hero(base, fx, fy)
    else:
        base = hero(base, fx, fy)
        draw_fx(base, fr, fx, fy - (48 if anchor == "body" else 0), mode)
    return base
