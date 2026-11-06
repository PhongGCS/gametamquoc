"""
art/vfx2/cung/tools/build.py — VFX Cung Thủ v2 (tên năng lượng lục-vàng).

Ảnh gốc (Meshy, nền đen) ở source/; hoạt hình dựng bằng numpy ở độ phân giải 2x rồi thu về 1x.
- Hiệu ứng ADD: làm việc trong "không gian ánh sáng" L = rgb*alpha (cộng dồn các lớp), xuất alpha = max kênh.
- Hiệu ứng thường (fx_tien_vu): premultiplied RGBA, ghép "over".
Màu ép về dải 13 bậc lục + vàng kim (PAL).

Chạy: cd art/vfx2/cung && uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/build.py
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


# ---------------------------------------------------------------- tiện ích
def load_light(name, thr=14):
    """Ảnh nền đen -> trường sáng L (H,W,3) 0..1 (đã trừ nhiễu nền)."""
    a = np.asarray(Image.open(SRC / f"{name}.png").convert("RGB"), float) / 255
    m = a.max(2, keepdims=True)
    k = np.clip((m - thr / 255) / (1 - thr / 255), 0, 1) / np.maximum(m, 1e-4)
    return a * k


def bbox(L, t=0.06):
    """Khung của vùng sáng chính (bỏ chấm nhiễu lẻ / vạch ở mép ảnh gốc)."""
    m = L.max(2) > t
    m[:6], m[-6:], m[:, :6], m[:, -6:] = False, False, False, False
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=12))
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    keep = np.isin(lab, 1 + np.where(sizes > sizes.max() * 0.02)[0]) & m
    ys, xs = np.where(keep)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def resize(L, w, h):
    ch = [np.asarray(Image.fromarray(L[..., i].astype(np.float32), "F").resize((w, h), Image.LANCZOS)) for i in range(L.shape[2])]
    return np.clip(np.stack(ch, 2), 0, None)


def rotate(L, deg):
    return np.clip(ndimage.rotate(L, deg, axes=(1, 0), reshape=True, order=1), 0, None)


def blit_add(dst, src, x, y, k=1.0):
    """Cộng src (h,w,c) vào dst, góc trên-trái tại (x,y) (float -> làm tròn)."""
    x, y = int(round(x)), int(round(y))
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    sx0, sy0, dx0, dy0 = max(0, -x), max(0, -y), max(0, x), max(0, y)
    dx1, dy1 = min(W, x + w), min(H, y + h)
    if dx1 > dx0 and dy1 > dy0:
        dst[dy0:dy1, dx0:dx1] += k * src[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]


def blit_over(dst, src, x, y, k=1.0):
    """dst, src: premult RGBA (h,w,4)."""
    x, y = int(round(x)), int(round(y))
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    sx0, sy0, dx0, dy0 = max(0, -x), max(0, -y), max(0, x), max(0, y)
    dx1, dy1 = min(W, x + w), min(H, y + h)
    if dx1 > dx0 and dy1 > dy0:
        s = k * src[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
        d = dst[dy0:dy1, dx0:dx1]
        d[:] = s + d * (1 - s[..., 3:4])


def glow_dot(r, color, soft=1.0):
    n = int(r * 3) + 2
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    d = np.sqrt(xx ** 2 + yy ** 2) / max(r, 0.5)
    g = np.exp(-(d ** 2) * 1.5 / soft)
    return g[..., None] * np.array(color, float)[None, None] / 255, n


def star(r, color, arms=4, rot=0.0):
    """Sao lóe (tia chữ thập) — ánh sáng."""
    n = int(r) + 2
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(float)
    ang = np.arctan2(yy, xx) - rot
    d = np.sqrt(xx ** 2 + yy ** 2)
    spike = np.abs(np.cos(ang * arms / 2)) ** 24
    g = np.clip(1 - d / r, 0, 1) ** 2 * (0.25 + spike) + np.exp(-(d / (r * 0.15 + 0.5)) ** 2)
    return np.clip(g, 0, 1.5)[..., None] * np.array(color, float)[None, None] / 255, n


def edge_fade(img, px):
    h, w = img.shape[:2]
    fy = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / px, 0, 1)
    fx = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / px, 0, 1)
    return img * (fy[:, None] * fx[None, :])[..., None]


def quantize(rgb):
    """rgb (N,3) -> màu gần nhất trong PAL (khoảng cách có trọng số độ sáng)."""
    wts = np.array([0.35, 0.5, 0.15])
    d = (((rgb[:, None, :] - PAL[None]) ** 2) * wts).sum(2)
    return PAL[d.argmin(1)]


def light_to_rgba(L, amax=1.0, gain=1.0):
    """Trường sáng (cộng sáng) -> RGBA uint8: alpha = max kênh, rgb = L/alpha ép dải."""
    L = np.clip(L * gain, 0, 1)
    a = L.max(2)
    rgb = L / np.maximum(a, 1e-4)[..., None] * 255
    out = np.zeros(L.shape[:2] + (4,), np.uint8)
    m = a > 1 / 255
    out[m, :3] = quantize(rgb[m]).astype(np.uint8)
    out[..., 3] = np.round(np.clip(a * amax, 0, 1) * 255).astype(np.uint8)
    out[~m] = 0
    return out


def prem_to_rgba(P):
    a = np.clip(P[..., 3], 0, 1)
    rgb = P[..., :3] / np.maximum(a, 1e-4)[..., None] * 255
    out = np.zeros(P.shape[:2] + (4,), np.uint8)
    m = a > 1 / 255
    out[m, :3] = quantize(np.clip(rgb[m], 0, 255)).astype(np.uint8)
    out[..., 3] = np.round(a * 255).astype(np.uint8)
    out[~m] = 0
    return out


def down2(arr):
    h, w = arr.shape[:2]
    return arr.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))


GREEN = (0x7E, 0xE0, 0x7E)
MINT = (0xF0, 0xFF, 0xE0)
GOLD = (0xE8, 0xC5, 0x47)
GOLD2 = (0xFF, 0xF2, 0xB8)


# ---------------------------------------------------------------- nguồn
def arrow_h(len2x):
    """Mũi tên ngang (trường sáng), dài len2x px; trả L, toạ độ mũi (x,y) trong ảnh."""
    L = load_light("arrow_h")
    x0, y0, x1, y1 = bbox(L)
    L = L[max(0, y0 - 6):y1 + 6, max(0, x0 - 6):x1 + 6]
    s = len2x / L.shape[1]
    L = resize(L, len2x, max(4, int(L.shape[0] * s)))
    m = L.max(2)
    tipx = np.where(m.max(0) > 0.1)[0].max()
    tipy = int(np.argmax(m[:, tipx - 3]))
    return L, tipx, tipy


def arrow_big(len2x):
    L = load_light("arrow_big")
    x0, y0, x1, y1 = bbox(L, 0.08)
    L = L[max(0, y0 - 6):y1 + 6, max(0, x0 - 6):x1 + 6]
    s = len2x / L.shape[1]
    L = resize(L, len2x, int(L.shape[0] * s))
    # mũi = điểm sáng nhất phần 1/4 bên phải trên trục giữa
    m = ndimage.gaussian_filter(L.max(2), 4)
    w = L.shape[1]
    sub = m[:, int(w * 0.72):]
    ty, tx = np.unravel_index(np.argmax(sub), sub.shape)
    return L, tx + int(w * 0.72), ty


def arrow_down(len2x):
    L = load_light("arrow_down")
    x0, y0, x1, y1 = bbox(L)
    L = L[max(0, y0 - 4):y1 + 4, max(0, x0 - 4):x1 + 4]
    s = len2x / L.shape[0]
    L = resize(L, max(4, int(L.shape[1] * s)), len2x)
    m = L.max(2)
    tipy = np.where(m.max(1) > 0.1)[0].max()
    tipx = int(np.argmax(m[tipy - 3]))
    return L, tipx, tipy


def leaves(size2x):
    L = load_light("leaves", thr=8)
    lab, n = ndimage.label(ndimage.binary_dilation(L.max(2) > 0.08, iterations=3))
    out = []
    for sl in ndimage.find_objects(lab):
        c = L[sl]
        if c.shape[0] < 40:
            continue
        s = size2x / max(c.shape[:2])
        out.append(resize(c, max(2, int(c.shape[1] * s)), max(2, int(c.shape[0] * s))))
    return out


def scroll_mod(w, shift, period, phase=0.0):
    x = np.arange(w) + shift
    t = 2 * math.pi * x / period
    return 0.78 + 0.22 * np.sin(t + phase) + 0.12 * np.sin(3 * t + 1.7 + phase)


# ---------------------------------------------------------------- k_1 Xuyên Tâm Tiễn
def fx_lien_tien():
    W, H, N = 512, 192, 4          # 2x  (1x: 256x96)
    A, tipx, tipy = arrow_h(360)
    aw = A.shape[1]
    lanes = [(-50, 108, 0.4), (0, 126, 0.0), (50, 108, 2.1)]   # (dy, tip x so với tâm, pha)
    rng = np.random.default_rng(3)
    sparks = rng.uniform(0, 1, (36, 3))
    frames = []
    for f in range(N):
        L = np.zeros((H, W, 3))
        for dy, tx, ph in lanes:
            # vệt sau mũi (x < tip-60) nhấp nháy, cuộn sang trái liền mạch theo chu kỳ 4 frame
            mod = scroll_mod(aw, f * 40, 160, ph)
            mod = np.where(np.arange(aw) < tipx - 70, mod, 1.0)
            Ai = A * mod[None, :, None]
            ox, oy = W / 2 + tx - tipx, H / 2 + dy - tipy
            blit_add(L, Ai, ox, oy, 0.95 if dy else 1.1)
            # đốm sáng đầu mũi nhấp nháy
            g, n = star(16 + 4 * math.sin(f * math.pi / 2 + ph), GOLD2, 4, f * 0.4)
            blit_add(L, g, W / 2 + tx - 6 - n, H / 2 + dy - n, 0.7)
        # hạt lục-vàng trôi ra sau (cuộn tuần hoàn)
        for i, (u, v, c) in enumerate(sparks):
            x = W / 2 + 120 - ((u * 340 + f * 85) % 340)
            y = H / 2 + (v - 0.5) * 150
            fade = np.clip((x - 20) / 120, 0, 1)
            g, n = glow_dot(2.2, GOLD if c > 0.5 else MINT)
            blit_add(L, g, x - n, y - n, 0.9 * fade)
        frames.append(edge_fade(L, 10))
    return frames, "add", (W // 2, H // 2), 12


# ---------------------------------------------------------------- k_4 Thiên Tiễn Giáng Thế
def fx_xuyen_van():
    W, H, N = 768, 352, 6          # 1x 384x176
    A, tipx, tipy = arrow_big(700)
    aw, ah = A.shape[1], A.shape[0]
    ox, oy = W / 2 + 150 - tipx, H / 2 - tipy
    rng = np.random.default_rng(7)
    stars = rng.uniform(0, 1, (14, 3))
    sparks = rng.uniform(0, 1, (40, 3))
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    cx, cy = W / 2 + 150, H / 2
    ang = np.arctan2(yy - cy, xx - cx)
    dist = np.hypot(xx - cx, yy - cy)
    frames = []
    for f in range(N):
        L = np.zeros((H, W, 3))
        mod = scroll_mod(aw, f * (240 / N), 240, 0.0)
        mod = np.where(np.arange(aw) < tipx - 160, mod, 1.0)
        pulse = 1.0 + 0.15 * math.cos(2 * math.pi * f / N)
        blit_add(L, A * mod[None, :, None], ox, oy, pulse)
        # tia sáng xoay quanh mũi (12 tia, xoay 30°/vòng lặp -> liền mạch)
        rot = (2 * math.pi / 12) * f / N
        rays = np.abs(np.cos((ang - rot) * 6)) ** 40 + 0.5 * np.abs(np.cos((ang + rot * 1.5) * 4 + 0.6)) ** 60
        fall = np.exp(-dist / (70 * pulse)) * np.clip(dist / 14, 0, 1)
        R = (rays * fall)[..., None]
        L += R * (0.35 * np.array(GOLD) / 255 + 0.15 * np.array(GREEN) / 255)
        core = np.exp(-(dist / (26 * pulse)) ** 2)[..., None]
        L += core * np.array(MINT) / 255 * 0.3
        # sao lấp lánh quanh mũi
        for u, v, p in stars:
            a = math.sin(2 * math.pi * (f / N + p)) * 0.5 + 0.5
            g, n = star(8 + 10 * a, GOLD2, 4, 0.0)
            blit_add(L, g, cx - 40 + u * 120 - n, cy + (v - 0.5) * 170 - n, a)
        # hạt trôi ra sau
        for u, v, c in sparks:
            x = cx - ((u * 640 + f * 640 / N) % 640)
            y = cy + (v - 0.5) * 90 * (1 + (cx - x) / 400)
            fade = np.clip((x - 20) / 160, 0, 1)
            g, n = glow_dot(2.5, GOLD if c > 0.4 else GREEN)
            blit_add(L, g, x - n, y - n, fade)
        frames.append(edge_fade(L, 14))
    return frames, "add", (W // 2, H // 2), 12


# ---------------------------------------------------------------- k_2 Vạn Tiễn Tề Phát
def to_prem(Lsrc, gamma=0.65, boost=1.0):
    """Trường sáng -> RGBA premult cho blend thường: alpha theo độ sáng (gamma <1 cho đậm hơn)."""
    m = Lsrc.max(2)
    a = np.clip(m * boost, 0, 1) ** gamma
    rgb = Lsrc / np.maximum(m, 1e-4)[..., None]
    return np.concatenate([rgb * a[..., None], a[..., None]], 2)


def fx_tien_vu():
    W, H, N = 640, 960, 10         # 1x 320x480, tâm ô = chân điểm đích
    cx, cy = W / 2, H / 2
    R = 250                        # bán kính 125 (1x) — trúng 130
    A, tipx, tipy = arrow_down(300)
    # nghiêng nhẹ 12° (rơi chéo từ trái-trên)
    tilt = 12
    Ar = rotate(A, tilt)
    m = Ar.max(2)
    rty = np.where(m.max(1) > 0.1)[0].max()
    rtx = int(np.argmax(m[rty - 3]))
    Pfall = to_prem(Ar, 0.6, 1.2)
    # mũi tên cắm: cắt bớt phần sau, mờ dần lên trên
    stuck = Pfall.copy()
    hh = stuck.shape[0]
    fadev = np.clip((np.arange(hh) - (rty - 120)) / 70, 0, 1)
    stuck *= fadev[:, None, None]
    # viền tối mỏng cho mũi tên cắm (nổi trên cỏ)
    sil = ndimage.binary_dilation(stuck[..., 3] > 0.45, iterations=3)
    sh = np.zeros_like(stuck)
    sh[..., :3] = np.array([0x1F, 0x5A, 0x32]) / 255
    sh[..., 3] = ndimage.gaussian_filter(sil.astype(float), 1.0) * 0.75 * fadev[:, None]
    sh[..., :3] *= sh[..., 3:4]
    stuck_o = sh.copy()
    blit_over(stuck_o, stuck, 0, 0)
    fall_o = np.zeros_like(Pfall)
    silf = ndimage.binary_dilation(Pfall[..., 3] > 0.55, iterations=2)
    fall_o[..., 3] = ndimage.gaussian_filter(silf.astype(float), 1.0) * 0.6
    fall_o[..., :3] = np.array([0x1F, 0x5A, 0x32]) / 255 * fall_o[..., 3:4]
    blit_over(fall_o, Pfall, 0, 0)

    rng = np.random.default_rng(11)
    pts = []
    while len(pts) < 28:
        x, y = rng.uniform(-1, 1, 2)
        if x * x + y * y < 0.9:
            pts.append((x * R, y * R * 0.92))
    land = np.sort(rng.uniform(2.2, 6.2, len(pts)))   # frame chạm đất (thực)
    rng.shuffle(land)
    fall_t = 1.4                                          # số frame rơi
    fall_d = 520                                          # quãng rơi (2x)
    dx = math.tan(math.radians(tilt)) * fall_d
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    rr = np.hypot((xx - cx), (yy - cy))
    frames = []
    for f in range(N):
        P = np.zeros((H, W, 4))
        # vòng trận vàng mờ trên đất (báo hiệu) — tròn thật
        k_ring = min(1.0, (f + 1) / 2.5) * (1 - max(0, f - 6) / 3.5)
        ring = np.exp(-((rr - R) / 5) ** 2) * 0.75 + np.exp(-((rr - R * 0.93) / 2.2) ** 2) * 0.45
        ring += np.clip(1 - rr / R, 0, 1) * 0.10
        ring *= k_ring
        rp = np.zeros((H, W, 4))
        rp[..., 3] = np.clip(ring, 0, 1)
        rp[..., :3] = np.array(GOLD) / 255 * rp[..., 3:4]
        blit_over(P, rp, 0, 0)
        # lớp chớp đất + mũi tên, sắp theo y
        items = sorted(range(len(pts)), key=lambda i: pts[i][1])
        flashes = np.zeros((H, W, 4))
        for i in items:
            px, py = cx + pts[i][0], cy + pts[i][1]
            t = f - land[i]
            if t < -fall_t:
                continue
            if t < 0:      # đang rơi
                k = (t + fall_t) / fall_t
                off = (1 - k)
                ax, ay = px - off * dx, py - off * fall_d
                blit_over(P, fall_o, ax - rtx, ay - rty, min(1, k * 2.5))
            else:          # đã cắm
                life = max(0.0, 1 - max(0, f - 7.0) / 2.6)
                blit_over(P, stuck_o, px - rtx + 6, py - rty + 26, life)
                if t < 2.4:
                    q = t / 2.4
                    fr = 26 + 46 * q
                    g = np.exp(-((xx - px) ** 2 / (fr * 1.2) ** 2 + (yy - py) ** 2 / (fr * 0.55) ** 2) * 1.6)
                    rim = np.exp(-((np.hypot((xx - px), (yy - py) / 0.45) - fr * 1.25) / 5) ** 2) * (1 - q)
                    # cột sáng ngắn bắn lên + tia chữ thập
                    col_ = np.exp(-((xx - px) / (5 + 4 * q)) ** 2) * np.clip(1 - (py - yy) / (90 * (1 - 0.5 * q)), 0, 1) * (yy <= py + 4)
                    cross = np.exp(-((yy - py) / 3) ** 2) * np.exp(-((xx - px) / (60 * (1 - q) + 8)) ** 2)
                    a = np.clip(g * 1.25 * (1 - q) ** 1.1 + rim * 0.9 + col_ * 0.9 * (1 - q) + cross * 0.8 * (1 - q), 0, 1)
                    fl = np.zeros((H, W, 4))
                    fl[..., 3] = a
                    hot = np.clip(g * (1 - q) * 1.6 + col_ * (1 - q), 0, 1)[..., None]
                    fl[..., :3] = (hot * np.array(GOLD2) / 255 + (1 - hot) * np.array(GOLD) / 255) * a[..., None]
                    blit_over(flashes, fl, 0, 0)
        # chớp lóe + tia vàng phía trên điểm cắm
        blit_over(P, flashes, 0, 0)
        frames.append(edge_fade(P, 10))
    return frames, "normal", (W // 2, H // 2), 12


# ---------------------------------------------------------------- k_3 Ảnh Bộ
def hero_ghost():
    im = Image.open(CLIENT / "hero_cung_nam_p1_down.png").convert("RGBA").crop((0, 0, 128, 128))
    a = np.asarray(im, float)[..., 3] / 255
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), float) / 255
    edge = np.clip(a - ndimage.binary_erosion(a > 0.5, iterations=5), 0, 1)
    edge = ndimage.gaussian_filter(edge, 1.6)
    body = ndimage.gaussian_filter(a, 2.5)
    yy = np.arange(256)[:, None] / 256
    L = (edge[..., None] * 1.3 * np.array(MINT) / 255 + body[..., None] * 0.35 * np.array(GREEN) / 255)
    L *= (0.4 + 0.6 * yy)[..., None] if False else 1.0
    return L


def fx_ung_nhan():
    W, H, N = 384, 384, 8          # 1x 192, tâm = thân (chân ở y=144 1x / 288 2x)
    cx, fy = W / 2, 288
    wind = load_light("wind")
    x0, y0, x1, y1 = bbox(wind)
    wind = wind[y0:y1, x0:x1]
    d = int(max(wind.shape[:2]) * 1.0)
    sq_ = np.zeros((d, d, 3))
    sq_[(d - wind.shape[0]) // 2:(d - wind.shape[0]) // 2 + wind.shape[0], (d - wind.shape[1]) // 2:(d - wind.shape[1]) // 2 + wind.shape[1]] = wind
    wind = resize(sq_, 512, 512)
    ghost = hero_ghost()           # 256x256, chân (64,120)*2 = (128,240)
    lv = leaves(26)
    rng = np.random.default_rng(5)
    frames = []
    for f in range(N):
        L = np.zeros((H, W, 3))
        ph = f / N
        # tàn ảnh: 2 bóng lục lệch trái/phải, lần lượt hiện rồi tan (lệch nửa chu kỳ)
        for side, p0 in ((-1, 0.0), (1, 0.5)):
            q = (ph - p0) % 1.0
            a = max(0.0, 1 - q / 0.55) ** 1.4
            if a <= 0:
                continue
            gx = cx + side * (34 + 30 * q) - 128
            blit_add(L, ghost, gx, fy - 240, 0.8 * a)
        # 2 vòng gió xoáy dẹt quanh người (dưới chân + ngang hông), xoay 45°/frame
        for (ry, wid, sq, k, dirn) in ((fy - 6, 250, 0.30, 0.9, 1), (fy - 92, 190, 0.34, 0.65, -1)):
            r = np.clip(ndimage.rotate(wind, dirn * 360 * ph, axes=(1, 0), reshape=False, order=1), 0, None)
            r = resize(r, wid, max(4, int(wid * sq)))
            blit_add(L, r, cx - r.shape[1] / 2, ry - r.shape[0] / 2, k)
        # lá bay vòng quanh (6 lá, 120°/vòng lặp)
        for i in range(6):
            th = 2 * math.pi * (i / 6 + ph / 3)
            x = cx + math.cos(th) * 110
            y = fy - 40 - 70 * ((i % 3) / 2) + math.sin(th) * 30
            depth = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(th))
            leaf = rotate(lv[i % len(lv)], (th * 180 / math.pi) * 1.0 + i * 50)
            s = 0.8 + 0.4 * depth
            leaf = resize(leaf, max(2, int(leaf.shape[1] * s)), max(2, int(leaf.shape[0] * s)))
            blit_add(L, leaf, x - leaf.shape[1] / 2, y - leaf.shape[0] / 2, 0.9 * depth)
        # vệt gió ngang (đường tốc độ) tuần hoàn
        for j in range(5):
            y = fy - 40 - j * 38
            u = ((j * 0.37 + ph) % 1.0)
            x = W - u * (W + 120)
            ln = np.zeros((10, 110, 3))
            prof = np.exp(-((np.arange(10) - 4.5) / 1.6) ** 2)[:, None] * np.linspace(1, 0, 110)[None]
            ln[:] = prof[..., None] * np.array(MINT) / 255
            blit_add(L, ln, x, y, 0.45 * math.sin(math.pi * u))
        frames.append(edge_fade(L, 10))
    return frames, "add", (W // 2, H // 2), 12


# ---------------------------------------------------------------- k_basic
def fx_arrow():
    A, tipx, tipy = arrow_h(124)
    L = np.zeros((32, 128, 3))
    blit_add(L, A, 122 - tipx, 16 - tipy, 1.15)
    return [edge_fade(L, 3)], "add", (64, 16), 12


EFFECTS = {"fx_lien_tien": fx_lien_tien, "fx_tien_vu": fx_tien_vu, "fx_ung_nhan": fx_ung_nhan,
           "fx_xuyen_van": fx_xuyen_van, "fx_arrow": fx_arrow}


def export(name):
    frames, mode, _, fps = EFFECTS[name]()
    out2, out1 = [], []
    for F in frames:
        if mode == "add":
            out2.append(light_to_rgba(F))
            out1.append(light_to_rgba(down2(F)))
        else:
            out2.append(prem_to_rgba(F))
            out1.append(prem_to_rgba(down2(F)))
    s2 = np.concatenate(out2, 1)
    s1 = np.concatenate(out1, 1)
    Image.fromarray(s2, "RGBA").save(OUT / f"{name}@2x.png")
    Image.fromarray(s1, "RGBA").save(OUT / f"{name}.png")
    h, w = out1[0].shape[:2]
    meta = {"cell": [w, h], "frames": len(frames), "fps": fps}
    # kiểm tra
    al = [o[..., 3] / 255 for o in out1]
    edge = max(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) for a in al)
    cols = s1[s1[..., 3] > 0][:, :3].astype(float)
    purple = int((np.abs(cols - PURPLE).sum(1) < 60).sum()) if len(cols) else 0
    chk = {"size": list(s1.shape[1::-1]), "edge_alpha_max": round(float(edge) * 255), "mean_alpha_max": round(float(max(a.mean() for a in al)), 3),
           "purple_px": purple, "n_colors": int(len({tuple(c) for c in cols.astype(int)}))}
    print(name, meta, chk)
    return meta, out1, mode, chk


# ---------------------------------------------------------------- preview
def grass(w, h):
    g = Image.open(CLIENT / "terrain_grass.png").convert("RGB")
    bg = Image.new("RGB", (w, h))
    for y in range(0, h, g.height):
        for x in range(0, w, g.width):
            bg.paste(g, (x, y))
    return np.asarray(bg, float)


HERO = Image.open(CLIENT / "hero_cung_nam_p1_down.png").convert("RGBA").crop((0, 0, 128, 128))


def put(base, fr, cx, cy, mode):
    h, w = fr.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    H, W = base.shape[:2]
    sx0, sy0, dx0, dy0 = max(0, -x0), max(0, -y0), max(0, x0), max(0, y0)
    dx1, dy1 = min(W, x0 + w), min(H, y0 + h)
    f = fr[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0].astype(float)
    a = f[..., 3:] / 255
    if mode == "add":
        base[dy0:dy1, dx0:dx1] = np.clip(base[dy0:dy1, dx0:dx1] + f[..., :3] * a, 0, 255)
    else:
        base[dy0:dy1, dx0:dx1] = base[dy0:dy1, dx0:dx1] * (1 - a) + f[..., :3] * a


def hero_on(base, x, y):
    im = Image.fromarray(base.astype(np.uint8)).convert("RGBA")
    im.alpha_composite(HERO, (int(x - 64), int(y - 120)))
    return np.asarray(im.convert("RGB"), float)


def scene(name, fr, mode, i):
    if name == "fx_tien_vu":
        W, H = 520, 560
        hx, hy = 70, 470
        base = hero_on(grass(W, H), hx, hy)
        put(base, fr, 300, 300, mode)        # chân điểm đích
        return base
    if name == "fx_ung_nhan":
        W, H = 280, 260
        base = hero_on(grass(W, H), 140, 200)
        put(base, fr, 140, 200 - 48, mode)
        return base
    # đạn: bay sang phải từ thân người dùng
    cw = fr.shape[1]
    W, H = 560, 220
    base = hero_on(grass(W, H), 60, 170)
    put(base, fr, 60 + 40 + cw / 2 + i * 14, 170 - 50, mode)
    return base


def preview(name, frames, mode, fps):
    imgs = [Image.fromarray(scene(name, fr, mode, i if len(frames) > 1 else 0).astype(np.uint8)) for i, fr in enumerate(frames)]
    reps = 3 if len(frames) <= 8 and name != "fx_tien_vu" else 1
    seq = imgs * reps
    seq[0].save(PRE / f"{name}.gif", save_all=True, append_images=seq[1:], duration=int(1000 / fps), loop=0)
    return imgs


def main():
    names = sys.argv[1:] or list(EFFECTS)
    entries_p = HERE / "sprites_entries.json"
    entries = json.loads(entries_p.read_text()) if entries_p.exists() else {}
    checks_p = PRE / "checks.json"
    checks = json.loads(checks_p.read_text()) if checks_p.exists() else {}
    peaks = {}
    for n in names:
        meta, out1, mode, chk = export(n)
        entries[n] = meta
        checks[n] = chk
        imgs = preview(n, out1, mode, meta["fps"])
        pk = {"fx_tien_vu": 6, "fx_lien_tien": 0, "fx_xuyen_van": 0, "fx_ung_nhan": 1, "fx_arrow": 0}[n]
        imgs[min(pk, len(imgs) - 1)].save(PRE / f"{n}_peak.png")
        # dải frame
        strip = Image.new("RGB", (sum(i.width for i in imgs), imgs[0].height))
        x = 0
        for im in imgs:
            strip.paste(im, (x, 0))
            x += im.width
        strip.save(PRE / f"{n}_strip.png")
    entries_p.write_text(json.dumps(entries, indent=1, ensure_ascii=False))
    checks_p.write_text(json.dumps(checks, indent=1))
    # contact: frame đỉnh 4 chiêu
    ps = [PRE / f"{n}_peak.png" for n in ("fx_lien_tien", "fx_tien_vu", "fx_ung_nhan", "fx_xuyen_van")]
    if all(p.exists() for p in ps):
        ims = [Image.open(p) for p in ps]
        Wc = max(i.width for i in ims)
        c = Image.new("RGB", (Wc * 2, max(ims[0].height, ims[1].height) + max(ims[2].height, ims[3].height)), (20, 20, 20))
        c.paste(ims[0], (0, 0)); c.paste(ims[1], (Wc, 0))
        y2 = max(ims[0].height, ims[1].height)
        c.paste(ims[2], (0, y2)); c.paste(ims[3], (Wc, y2))
        c.save(PRE / "contact.png")


if __name__ == "__main__":
    main()
