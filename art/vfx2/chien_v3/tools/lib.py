"""Thư viện dựng frame VFX nhánh chien (Hỏa Long). Vẽ ở 2x (S=2), toạ độ truyền vào theo đơn vị 1x."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "source"
S = 2  # hệ số siêu mẫu

# ---------------------------------------------------------------- màu
def hx(h):
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]

# dải lửa 12 bậc (đỏ sẫm -> viền #B8321A -> chính #FF7A2A -> vàng kim -> lõi #FFF1B0)
FIRE = np.array([hx(h) for h in (
    "5E1A0C", "8A2412", "B8321A", "D84A1E", "F0621F", "FF7A2A",
    "FF9838", "FFB547", "FFD066", "FFE38F", "FFF1B0", "FFFBE8")], float)
# đá / đất cháy (chỉ dùng cho hiệu ứng blend thường: thiên thạch, đá vụn, vết nứt)
ROCK = np.array([hx(h) for h in ("24150E", "3F2618", "5E3B26", "7E5435", "9C6E48")], float)
PAL_ALL = np.concatenate([FIRE, ROCK])


def quantize(rgb, pal):
    """Ánh xạ mỗi điểm ảnh về màu gần nhất (khoảng cách có trọng số độ sáng)."""
    h, w, _ = rgb.shape
    flat = rgb.reshape(-1, 3)
    wts = np.array([0.30, 0.59, 0.11]) ** 0.5 * np.array([1.0, 1.25, 0.8])
    idx = np.empty(len(flat), int)
    for i in range(0, len(flat), 150000):
        d = (((flat[i:i + 150000, None, :] - pal[None]) * wts) ** 2).sum(2)
        idx[i:i + 150000] = d.argmin(1)
    return pal[idx].reshape(h, w, 3)


def heat_rgba(H, gain=2.4, amax=1.0):
    """Trường nhiệt H (>=0) -> (rgb thẳng, alpha). Nhiệt cao = sáng (lõi)."""
    t = np.clip(H / 1.15, 0, 1) * (len(FIRE) - 1)
    i0 = np.floor(t).astype(int)
    i1 = np.minimum(i0 + 1, len(FIRE) - 1)
    f = (t - i0)[..., None]
    rgb = FIRE[i0] * (1 - f) + FIRE[i1] * f
    a = amax * (1 - np.exp(-gain * H))
    return rgb, a


# ---------------------------------------------------------------- lớp ảnh (premultiplied float, 0..1)
def load_cut(name):
    im = np.asarray(Image.open(SRC / name).convert("RGBA")).astype(float) / 255
    pm = im.copy()
    pm[..., :3] *= pm[..., 3:4]
    return pm


def sample(src, ys, xs):
    """map_coordinates trên ảnh premult (H,W,4) tại toạ độ (ys,xs) -> (...,4)."""
    out = np.stack([ndimage.map_coordinates(src[..., c], [ys, xs], order=1, mode="constant", cval=0)
                    for c in range(4)], -1)
    return out


def place(canvas_shape, src, cx, cy, scale, angle=0.0, anchor=None, sy=None, alpha=1.0):
    """Đặt ảnh src (premult) tâm `anchor` (px nguồn) tại (cx,cy) (px canvas 2x), phóng scale, xoay angle (rad)."""
    H, W = canvas_shape
    h, w = src.shape[:2]
    ax, ay = anchor if anchor is not None else (w / 2, h / 2)
    sx = scale
    sy = scale if sy is None else sy
    R = max(w, h) * max(sx, sy) * 1.5
    x0, x1 = int(max(0, cx - R)), int(min(W, cx + R))
    y0, y1 = int(max(0, cy - R)), int(min(H, cy + R))
    out = np.zeros((H, W, 4))
    if x1 <= x0 or y1 <= y0:
        return out
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    dx, dy = xx - cx, yy - cy
    c, s = np.cos(-angle), np.sin(-angle)
    u = (c * dx - s * dy) / sx + ax
    v = (s * dx + c * dy) / sy + ay
    out[y0:y1, x0:x1] = sample(src, v, u) * alpha
    return out


# ---------------------------------------------------------------- rồng uốn theo đường cong
class Dragon:
    def __init__(self):
        self.src = load_cut("cut_dragon.png")
        self.h, self.w = self.src.shape[:2]
        self.spine = 296.0
        self.mouth = (1150.0, 232.0)  # điểm ngoạm (px nguồn)
        rng = np.random.default_rng(7)
        n = ndimage.zoom(rng.random((24, 80)), (self.h / 24, self.w / 80), order=3)[: self.h, : self.w]
        self.noise = (n - n.min()) / (n.max() - n.min())

    def render(self, shape, path, length=None, flip=False, dissolve=0.0, cut_tail=None, alpha=1.0):
        """path: (N,2) điểm (px canvas) từ ĐUÔI tới ĐẦU, vị trí sống lưng. Chiều dài nguồn trải theo path.
        dissolve 0..1: tan từ đuôi lên đầu. cut_tail: arc-length (px canvas) dưới đó ẩn (rồng chưa chui ra)."""
        H, W = shape
        p = np.asarray(path, float)
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
        s = np.concatenate([[0], np.cumsum(seg)])
        L = s[-1] if length is None else length
        # lấy mẫu dày
        ns = max(2, int(L / 0.6))
        st = np.linspace(0, s[-1], ns)
        P = np.stack([np.interp(st, s, p[:, 0]), np.interp(st, s, p[:, 1])], 1)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        N = np.stack([-T[:, 1], T[:, 0]], 1) * (-1 if flip else 1)
        k = L / self.w  # px canvas / px nguồn
        half = self.h * k * 0.75
        x0, x1 = int(max(0, P[:, 0].min() - half)), int(min(W, P[:, 0].max() + half))
        y0, y1 = int(max(0, P[:, 1].min() - half)), int(min(H, P[:, 1].max() + half))
        out = np.zeros((H, W, 4))
        if x1 <= x0 or y1 <= y0:
            return out
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        q = np.stack([xx.ravel(), yy.ravel()], 1)
        d, i = cKDTree(P).query(q, distance_upper_bound=half * 1.4)
        ok = np.isfinite(d)
        i = np.where(ok, i, 0)
        rel = q - P[i]
        v = (rel * N[i]).sum(1)
        along = (rel * T[i]).sum(1)
        ui = st[i] + along
        u = ui / k
        vs = self.spine + v / k
        u = np.where(ok, u, -10)
        smp = sample(self.src, vs, u)
        m = np.ones(len(u))
        if dissolve > 0:
            nz = ndimage.map_coordinates(self.noise, [np.clip(vs, 0, self.h - 1), np.clip(u, 0, self.w - 1)], order=1)
            thr = dissolve * 1.7 - (u / self.w) * 0.7   # đuôi (u nhỏ) tan trước
            m = np.clip((nz + 0.35 - thr) * 5, 0, 1) * (1 - ss((dissolve - 0.6) / 0.4))
        if cut_tail is not None:
            m = m * np.clip((ui - cut_tail) / (6 * S), 0, 1)
        smp *= (m * alpha)[:, None]
        out[y0:y1, x0:x1] = smp.reshape(y1 - y0, x1 - x0, 4)
        return out


# ---------------------------------------------------------------- vẽ nhiệt (procedural)
def splat(Hf, x, y, rx, ry, val, ang=0.0):
    """Cộng 1 đốm gauss elip vào trường nhiệt Hf (toạ độ canvas 2x)."""
    Hh, Ww = Hf.shape
    R = 3 * max(rx, ry)
    x0, x1 = int(max(0, x - R)), int(min(Ww, x + R + 1))
    y0, y1 = int(max(0, y - R)), int(min(Hh, y + R + 1))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    dx, dy = xx - x, yy - y
    c, s = np.cos(ang), np.sin(ang)
    u = (c * dx + s * dy) / rx
    v = (-s * dx + c * dy) / ry
    Hf[y0:y1, x0:x1] += val * np.exp(-0.5 * (u * u + v * v))


def line_heat(Hf, pts, w, val):
    """Vẽ nét (polyline) mềm vào trường nhiệt."""
    pts = np.asarray(pts, float)
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.linalg.norm(b - a) / (w * 0.5)))
        for t in np.linspace(0, 1, n, endpoint=False):
            p = a + (b - a) * t
            splat(Hf, p[0], p[1], w, w, val)


def fbm(shape, seed, scales=(6, 12, 24), wrap=False):
    rng = np.random.default_rng(seed)
    H, W = shape
    acc = np.zeros(shape)
    amp = 1.0
    tot = 0
    for sc in scales:
        g = rng.random((sc, sc))
        if wrap:
            g = np.pad(g, 3, mode="wrap")
            z = ndimage.zoom(g, (H / sc, W / sc), order=3)
            o = int(3 * H / sc)
            z = z[o:o + H, o:o + W]
        else:
            z = ndimage.zoom(g, (H / sc, W / sc), order=3)[:H, :W]
        acc += amp * z
        tot += amp
        amp *= 0.55
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-9)


def ring_heat(shape, cx, cy, r, width, val, ry_scale=1.0, noise=None, flick=0.0):
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    d = np.sqrt((xx - cx) ** 2 + ((yy - cy) / ry_scale) ** 2)
    band = np.exp(-0.5 * ((d - r) / width) ** 2)
    if noise is not None:
        band *= (1 - flick) + flick * 2 * noise
    return val * band


# ---------------------------------------------------------------- compositing
def over(dst, src):
    """premult over: src lên dst."""
    return src + dst * (1 - src[..., 3:4])


def heat_layer(Hf, gain=2.4, amax=1.0):
    rgb, a = heat_rgba(Hf, gain, amax)
    out = np.zeros(Hf.shape + (4,))
    out[..., :3] = rgb / 255 * a[..., None]
    out[..., 3] = a
    return out


def add_light(light, layer):
    """ADD: tích luỹ ánh sáng = rgb*a."""
    return light + layer[..., :3]


def light_to_rgba(light):
    a = np.clip(light.max(-1), 0, 1)
    rgb = light / np.maximum(a[..., None], 1e-6)
    return np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1)


def premult_to_rgba(pm):
    a = np.clip(pm[..., 3], 0, 1)
    rgb = pm[..., :3] / np.maximum(a[..., None], 1e-6)
    return np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1)


def edge_fade(rgba, px):
    H, W = rgba.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]).astype(float)
    rgba = rgba.copy()
    rgba[..., 3] *= np.clip(d / px, 0, 1) ** 1.5
    return rgba


def finalize(rgba2x, fade_px=6, pal=FIRE):
    """rgba thẳng 2x (0..1) -> (img1x uint8, img2x uint8) đã ép màu + mờ mép."""
    out = []
    for f in (1, 2):
        if f == 1:
            pm = rgba2x.copy()
            pm[..., :3] *= pm[..., 3:4]
            h, w = pm.shape[:2]
            pm = pm.reshape(h // 2, 2, w // 2, 2, 4).mean((1, 3))
            r = premult_to_rgba(pm)
        else:
            r = rgba2x
        r = edge_fade(r, fade_px * (2 if f == 2 else 1))
        a = r[..., 3]
        a = np.where(a < 6 / 255, 0, a)
        rgb = quantize(r[..., :3] * 255, pal)
        rgb = np.where(a[..., None] > 0, rgb, 0)
        out.append(np.dstack([rgb, np.round(a * 255)]).astype(np.uint8))
    return out


def ss(v):
    return 0.0 if v <= 0 else 1.0 if v >= 1 else v * v * (3 - 2 * v)


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3
