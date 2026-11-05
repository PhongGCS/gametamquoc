"""
art/vfx/tools/vfx_lib.py — nền vẽ VFX procedural (không AI, không viền).

Mỗi frame vẽ một trường "năng lượng sáng" L (float) ở độ phân giải 2x.
Màu = bậc thang 5 màu của nguyên tố (viền tối → highlight viền → chính → highlight chính → lõi)
chọn theo L; alpha = amax * (1 - exp(-g*L)). Vì RGB chỉ lấy từ bậc thang (đều nằm trong
bảng STYLE_GUIDE §6 + highlight §5), mọi điểm ảnh đúng bảng màu tuyệt đối; độ mềm nằm ở alpha.
"""

import colorsys
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "art" / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

# STYLE_GUIDE §6 — Hiệu ứng kỹ năng (lõi, chính, viền tối dần)
ELEMENTS = {
    "fire": ("FFF1B0", "FF7A2A", "B8321A"),
    "lightning": ("FFFFFF", "8FD3FF", "3A6EA5"),
    "heal": ("F0FFE0", "7EE07E", "2E8B57"),
    "buff": ("FFF6C8", "FFD34D", "C9873A"),
    "wind": ("E8FFFF", "6FE3FF", "2A8FA8"),
    "array": ("F4E6FF", "B36BFF", "5A2E8F"),
    "phys": ("FFFFFF", "FFE2B0", "C9873A"),
    "earth": ("F3DFA8", "C9A35A", "6B4A22"),
}
THRESH = (0.22, 0.45, 0.75, 1.1)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def highlight(rgb):
    """Cùng công thức highlight với process_sprite.palette_from_style_guide (§5)."""
    r, g, b = (c / 255 for c in rgb)
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    hl = colorsys.hls_to_rgb(hh, min(1, ll + (1 - ll) * 0.35), ss)
    return tuple(round(c * 255) for c in hl)


def ramp(el):
    core, main, edge = (hexrgb(h) for h in ELEMENTS[el])
    return np.array([edge, highlight(edge), main, highlight(main), core], dtype=np.uint8)


def reference_set():
    _, pal = palette_from_style_guide()
    return {tuple(int(v) for v in c) for c in pal}


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 2


class Canvas:
    def __init__(self, w, h, ss=2):
        self.w, self.h, self.ss = w, h, ss
        self.W, self.H = w * ss, h * ss
        xs = (np.arange(self.W) + 0.5) / ss
        ys = (np.arange(self.H) + 0.5) / ss
        self.X, self.Y = np.meshgrid(xs, ys)
        self.L = np.zeros((self.H, self.W))

    # ---- vùng tính (cắt theo khung bao để nhanh)
    def win(self, x0, y0, x1, y1):
        s = self.ss
        i0, i1 = max(0, int(math.floor(y0 * s))), min(self.H, int(math.ceil(y1 * s)) + 1)
        j0, j1 = max(0, int(math.floor(x0 * s))), min(self.W, int(math.ceil(x1 * s)) + 1)
        if i0 >= i1 or j0 >= j1:
            return None
        return (slice(i0, i1), slice(j0, j1))

    def blob(self, cx, cy, r, a=1.0, ry=None):
        ry = ry or r
        W = self.win(cx - 3 * r, cy - 3 * ry, cx + 3 * r, cy + 3 * ry)
        if W is None or a == 0:
            return
        self.L[W] += a * np.exp(-(((self.X[W] - cx) / r) ** 2 + ((self.Y[W] - cy) / ry) ** 2))

    def stroke(self, pts, w, a=1.0):
        pts = np.asarray(pts, float)
        n = len(pts)
        w = np.broadcast_to(np.asarray(w, float), (n,)).copy()
        a = np.broadcast_to(np.asarray(a, float), (n,)).copy()
        if n < 2 or a.max() <= 0:
            return
        m = 3 * w.max()
        W = self.win(pts[:, 0].min() - m, pts[:, 1].min() - m, pts[:, 0].max() + m, pts[:, 1].max() + m)
        if W is None:
            return
        X, Y = self.X[W], self.Y[W]
        best = np.zeros_like(X)
        for i in range(n - 1):
            p, q = pts[i], pts[i + 1]
            d = q - p
            l2 = d @ d + 1e-9
            t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / l2, 0, 1)
            dx = X - (p[0] + t * d[0])
            dy = Y - (p[1] + t * d[1])
            ww = w[i] + (w[i + 1] - w[i]) * t
            aa = a[i] + (a[i + 1] - a[i]) * t
            np.maximum(best, aa * np.exp(-(dx * dx + dy * dy) / (ww * ww + 1e-9)), out=best)
        self.L[W] += best

    def ring(self, cx, cy, r, w, a=1.0, ry_scale=1.0, mod=None):
        m = r + 3 * w
        W = self.win(cx - m, cy - m * ry_scale - 3 * w, cx + m, cy + m * ry_scale + 3 * w)
        if W is None or a == 0:
            return
        dx = self.X[W] - cx
        dy = (self.Y[W] - cy) / ry_scale
        d = np.sqrt(dx * dx + dy * dy) - r
        v = a * np.exp(-(d / w) ** 2)
        if mod is not None:
            v = v * mod(np.arctan2(dy, dx))
        self.L[W] += v

    def disk(self, cx, cy, r, a=1.0, soft=4.0, ry_scale=1.0):
        W = self.win(cx - r - 4 * soft, cy - (r + 4 * soft) * ry_scale, cx + r + 4 * soft, cy + (r + 4 * soft) * ry_scale)
        if W is None or a == 0:
            return
        d = np.sqrt((self.X[W] - cx) ** 2 + ((self.Y[W] - cy) / ry_scale) ** 2)
        self.L[W] += a / (1 + np.exp((d - r) / soft))

    def mask_poly(self, polys, blur=0.0):
        s = self.ss * 2
        img = Image.new("L", (self.W * 2, self.H * 2))
        dr = ImageDraw.Draw(img)
        for pts in polys:
            dr.polygon([(x * s, y * s) for x, y in pts], fill=255)
        img = img.resize((self.W, self.H), Image.BOX)
        m = np.asarray(img, float) / 255
        if blur:
            m = ndimage.gaussian_filter(m, blur * self.ss)
        return m

    def poly(self, pts, a=1.0, blur=0.0):
        self.L += a * self.mask_poly([pts], blur)

    def text_mask(self, ch, font_path, size, cx, cy, blur=0.0, index=0):
        s = self.ss * 2
        img = Image.new("L", (self.W * 2, self.H * 2))
        font = ImageFont.truetype(font_path, int(size * s), index=index)
        ImageDraw.Draw(img).text((cx * s, cy * s), ch, font=font, fill=255, anchor="mm")
        img = img.resize((self.W, self.H), Image.BOX)
        m = np.asarray(img, float) / 255
        if blur:
            m = ndimage.gaussian_filter(m, blur * self.ss)
        return m

    def noise(self, scale, seed):
        rng = np.random.default_rng(seed)
        n = ndimage.gaussian_filter(rng.standard_normal((self.H, self.W)), scale * self.ss, mode="wrap")
        n = (n - n.min()) / (n.max() - n.min() + 1e-9)
        return n

    def edge_fade(self, px=4.0, top=None):
        """Đưa năng lượng về 0 sát mép ô (tránh cắt cụt khi phát)."""
        def r(d, p):
            return np.clip(d / p, 0, 1) ** 1.5 if p > 0 else 1.0
        m = r(self.X, px) * r(self.w - self.X, px) * r(self.h - self.Y, px) * r(self.Y, top if top is not None else px)
        self.L *= m


def render(L_frames, el, amax=0.92, gain=1.8):
    """Danh sách trường L (cùng kích thước) -> ảnh RGBA uint8 1 hàng."""
    pal = ramp(el)
    out = []
    for L in L_frames:
        idx = np.searchsorted(np.array(THRESH), L, side="right")
        rgb = pal[idx]
        a = amax * (1 - np.exp(-gain * np.clip(L, 0, None)))
        a8 = np.round(a * 255).astype(np.uint8)
        a8[a8 < 3] = 0
        rgb[a8 == 0] = 0
        out.append(np.dstack([rgb, a8]))
    return np.concatenate(out, axis=1)


def downsample(L, f=2):
    h, w = L.shape
    return L.reshape(h // f, f, w // f, f).mean(axis=(1, 3))
