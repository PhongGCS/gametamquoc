"""c_2 Hỏa Long Xuất Hải (đánh xa): tụ lực / đạn rồng bay / nổ. Blend THƯỜNG.
Mỗi hàm trả (list frame RGBA thẳng 0..1 ở 2x, (W,H) 1x, fps)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from lib import (S, SRC, ease_out, fbm, heat_layer, load_cut, over, place, premult_to_rgba, ring_heat, splat,
                 sample, ss)

# ---------------------------------------------------------------- rồng thân dài (cut_dragon_long.png 1246x489)
# (v3a dùng cut_dragon_fat.png — người dùng chê "mập quá", đã thay)
CUT = "cut_dragon_long.png"
SNOUT = (1215.0, 195.0)   # chóp mõm trên (px nguồn)
NECK_U = 930.0            # cổ: phía phải là đầu (cứng), phía trái là thân + cổ (uốn)
MOUTH = (1120.0, 262.0)   # trong miệng (lửa phụt)
TAIL = (40.0, 350.0)      # gốc chùm lửa đuôi
BBOX_CY = 244.0


def _src_scaled(k2):
    im = Image.open(SRC / CUT).convert("RGBA")
    w, h = im.size
    a = np.asarray(im).astype(float) / 255
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:4]
    W2, H2 = int(round(w * k2)), int(round(h * k2))
    chans = [np.asarray(Image.fromarray(pm[..., c].astype(np.float32), "F").resize((W2, H2), Image.LANCZOS))
             for c in range(4)]
    out = np.clip(np.stack(chans, -1), 0, 1)
    out[..., :3] = np.minimum(out[..., :3], out[..., 3:4])
    return out, a


def _flame_weight(a_src, k2, shape2):
    """Trọng số 'là lửa' (0..1): phần mảnh nằm ngoài lõi thân (vây lửa lưng, bờm, chùm đuôi) có màu lửa sáng.
    Mặt rồng và sừng (nâu) không lắc."""
    h, w = a_src.shape[:2]
    rgb = a_src[..., :3] * 255
    op = a_src[..., 3] > 0.5
    disk = np.hypot(*np.mgrid[-14:15, -14:15]) <= 14
    core = ndimage.binary_dilation(ndimage.binary_opening(op, structure=disk), iterations=5)
    fl = ((rgb[..., 0] > 200) & (rgb[..., 1] > 80)).astype(float) * op
    uu = np.arange(w)[None, :] * np.ones((h, 1))
    vv = np.arange(h)[:, None] * np.ones((1, w))
    tail = np.clip((200 - uu) / 40.0, 0, 1)
    thin = np.maximum((~core).astype(float), tail)
    face = (uu > 990) & (vv > 120)
    wgt = thin * fl * (~face)
    wgt = ndimage.gaussian_filter(wgt, 3)
    im = Image.fromarray(wgt.astype(np.float32), "F").resize((shape2[1], shape2[0]), Image.BILINEAR)
    return np.clip(np.asarray(im) * 1.4, 0, 1)


def _loop_noise(shape, seed, th):
    """trường nhiễu lặp theo pha th (2 trường kết hợp cos/sin)."""
    n1 = fbm(shape, seed, (5, 10, 20)) - 0.5
    n2 = fbm(shape, seed + 1, (5, 10, 20)) - 0.5
    return n1 * np.cos(th) + n2 * np.sin(th)


class FatDragon:
    def __init__(self, k1):
        """k1: px 1x / px nguồn."""
        self.k1 = k1
        self.k2 = k1 * S
        self.src, a_src = _src_scaled(self.k2)
        self.h2, self.w2 = self.src.shape[:2]
        self.flame = _flame_weight(a_src, self.k2, (self.h2, self.w2))
        self.nx = [fbm((self.h2, self.w2), 31 + j, (6, 12, 24)) - 0.5 for j in range(4)]

    def warp(self, th, amp_tail=10.0, amp_head=1.2, lam=200.0, flame_amp=3.2, flick=1.0):
        """Ảnh rồng (premult, cỡ nguồn-2x) đã uốn sóng pha th. Đơn vị amp/lam: px 1x."""
        h, w = self.h2, self.w2
        k2 = self.k2
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        neck = NECK_U * k2
        d = np.maximum(neck - xx, 0) / S                       # khoảng cách từ cổ về đuôi (px 1x)
        A = amp_head + (amp_tail - amp_head) * np.clip(d / 150.0, 0, 1) ** 1.3
        dy = A * np.sin(2 * np.pi * d / lam - th) * S
        # nghiêng nhẹ theo sóng (đạo hàm) để thân không bị xén mỏng
        slope = A * 2 * np.pi / lam * np.cos(2 * np.pi * d / lam - th)
        cy = self.h2 * 0.5
        sx = -(yy - cy) * slope * 0.35
        # lửa lay động (nhiễu lặp), lửa thổi về sau (sang trái)
        fw = self.flame
        n1 = self.nx[0] * np.cos(th) + self.nx[1] * np.sin(th)
        n2 = self.nx[2] * np.cos(th) + self.nx[3] * np.sin(th)
        fx = fw * (n1 * flame_amp * 2.2 + 0.6) * S * flick
        fy = fw * (n2 * flame_amp * 2.2) * S * flick
        u = xx - sx + fx
        v = yy - dy + fy
        return sample(self.src, v, u)


# ---------------------------------------------------------------- tiện ích
def _embers(Hf, pts, size=1.6, val=1.4):
    for (x, y, a, sz) in pts:
        if a > 0:
            splat(Hf, x, y, size * S * sz, size * S * sz, val * a)


def _paste(dst_shape, img, x0, y0):
    out = np.zeros(dst_shape + (4,))
    H, W = dst_shape
    h, w = img.shape[:2]
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(W, x0 + w), min(H, y0 + h)
    if xb > xa and yb > ya:
        out[ya:yb, xa:xb] = img[ya - y0:yb - y0, xa - x0:xb - x0]
    return out


def _glow(pm, rad, col=(1.0, 0.42, 0.12), amt=0.5):
    """quầng sáng cam mềm quanh hình (premult), đặt DƯỚI hình."""
    a = ndimage.gaussian_filter(pm[..., 3], rad)
    a = np.clip(a * amt, 0, 1)
    g = np.zeros_like(pm)
    g[..., :3] = np.array(col)[None, None] * a[..., None]
    g[..., 3] = a
    return g


# ====================================================================== đạn: rồng bay
def hoa_long_bay():
    W, H, n = 512, 224, 8
    k1 = 0.28
    D = FatDragon(k1)
    shape = (H * S, W * S)
    # đặt: chóp mõm tại x=348, giữa bbox nguồn tại y=112
    ox = int(round((348 - SNOUT[0] * k1) * S))
    oy = int(round((H / 2 - BBOX_CY * k1) * S))
    rng = np.random.default_rng(5)
    # tàn lửa rơi ra từ thân/lưng/đuôi, bay về sau (trái) và rơi xuống — tuần hoàn
    emb = [(rng.uniform(60, 330), rng.uniform(-40, 40), rng.uniform(0, 1), rng.uniform(0.6, 1.3), rng.uniform(25, 70))
           for _ in range(46)]
    # lưỡi lửa đuôi: hạt trôi sang trái
    tailp = [(rng.uniform(0, 1), rng.uniform(-10, 10), rng.uniform(0.7, 1.3)) for _ in range(22)]
    tail_x, tail_y = ox / S + TAIL[0] * k1, oy / S + TAIL[1] * k1
    mouth = (ox / S + MOUTH[0] * k1, oy / S + MOUTH[1] * k1)
    frames = []
    for i in range(n):
        th = 2 * np.pi * i / n
        drag = _paste(shape, D.warp(th), ox, oy)
        # quầng sáng lửa (nhấp nháy theo pha)
        pm = _glow(drag, 5 * S, amt=0.55 + 0.08 * np.sin(th * 2))
        Hf = np.zeros(shape)
        # vệt lửa đuôi
        for (o, dy, sz) in tailp:
            p = (i / n + o) % 1.0
            x = (tail_x + 34 - p * 38) * S
            y = (tail_y + dy * (0.5 + p) + 6 * np.sin(2 * np.pi * (p * 1.3 + o))) * S
            splat(Hf, x, y, (5 - 3 * p) * S * sz, (3 - 1.5 * p) * S * sz, 0.42 * (1 - p) ** 1.3)
        # hơi lửa trong miệng (nhấp nháy)
        fl = 0.55 + 0.25 * np.sin(th * 2 + 1)
        splat(Hf, mouth[0] * S, mouth[1] * S, 7 * S, 4.5 * S, fl)
        splat(Hf, (mouth[0] + 6 + 3 * np.sin(th)) * S, (mouth[1] - 1) * S, 5 * S, 3 * S, fl * 0.7)
        pm = over(pm, heat_layer(Hf, 2.3, 0.95))
        pm = over(pm, drag)
        # tàn lửa (lớp trên)
        He = np.zeros(shape)
        pts = []
        for (x0, y0, o, sz, fall) in emb:
            p = (i / n + o) % 1.0
            x = x0 - p * 55
            y = H / 2 + y0 * 0.6 + p * p * fall * 0.6 + 8
            pts.append((x * S, y * S, np.sin(np.pi * p) ** 0.8, sz))
        _embers(He, pts, 1.3, 1.6)
        pm = over(pm, heat_layer(He, 3.0))
        frames.append(premult_to_rgba(pm))
    return frames, (W, H), 16


# ====================================================================== nổ: rồng bổ xuống
def _crack(rng, n_branch=7, rmax=60):
    lines = []
    for b in range(n_branch):
        a = b * 2 * np.pi / n_branch + rng.uniform(-0.35, 0.35)
        p = np.array([0.0, 0.0])
        pts = [p.copy()]
        ln = rng.uniform(0.6, 1.0) * rmax
        for s in range(7):
            a += rng.uniform(-0.5, 0.5)
            p = p + np.array([np.cos(a), np.sin(a) * 0.55]) * ln / 7
            pts.append(p.copy())
        lines.append(np.array(pts))
        if rng.random() < 0.7:
            q = pts[rng.integers(2, 5)].copy()
            a2 = a + rng.choice([-1, 1]) * rng.uniform(0.6, 1.1)
            sub = [q.copy()]
            for s in range(3):
                q = q + np.array([np.cos(a2), np.sin(a2) * 0.55]) * ln / 7 * 0.8
                sub.append(q.copy())
            lines.append(np.array(sub))
    return lines


def _rock_poly(rng, r):
    k = rng.integers(5, 8)
    ang = np.sort(rng.uniform(0, 2 * np.pi, k))
    rad = r * rng.uniform(0.65, 1.0, k)
    return np.stack([np.cos(ang) * rad, np.sin(ang) * rad], 1)


def _burst_src():
    b = load_cut("cut_burst.png")
    cy = 321
    top = b[:cy]
    full = np.concatenate([top, top[::-1][:, ::-1]], 0)
    return full, (full.shape[1] / 2, cy)


def hoa_long_no():
    W = H = 448
    n = 12
    shape = (H * S, W * S)
    cx, cy = W / 2 * S, H / 2 * S          # chân mục tiêu
    k1 = 0.25
    D = FatDragon(k1)
    burst, banc = _burst_src()
    rng = np.random.default_rng(77)
    cracks = _crack(rng, 8, 78)
    noise = fbm(shape, 4, (8, 16, 32))
    dis_noise = fbm((D.h2, D.w2), 12, (6, 12, 24))
    debris = []
    for d in range(18):
        a = rng.uniform(-np.pi, 0) if d < 14 else rng.uniform(0, np.pi)
        v = rng.uniform(70, 150)
        debris.append((np.cos(a) * v, np.sin(a) * v * 0.55 - rng.uniform(40, 95), rng.uniform(3, 7), _rock_poly(rng, 1.0),
                       rng.uniform(0, 6)))
    smoke = [(rng.uniform(-80, 80), rng.uniform(-30, 20), rng.uniform(14, 28), rng.uniform(0, 1)) for _ in range(14)]
    embers = [(rng.uniform(-np.pi, 0), rng.uniform(60, 170), rng.uniform(0, 0.5), rng.uniform(0.6, 1.3)) for _ in range(50)]
    # hướng rồng bổ: từ trên-trái xuống, 58° dưới phương ngang
    ang = np.deg2rad(58)
    frames = []
    for i in range(n):
        pm = np.zeros(shape + (4,))
        end = 1 - ss((i - 8) / 3.6)
        # ---------- lớp đất: vết cháy + nứt
        if i >= 1:
            img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)
            grow = ease_out((i - 1) / 2.5)
            rx, ry = 70 * S * grow, 36 * S * grow
            dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(36, 21, 14, int(160 * end)))
            for ln in cracks:
                m = max(2, int(len(ln) * min(1, grow * 1.2)))
                pts = [(cx + p[0] * S, cy + p[1] * S) for p in ln[:m]]
                dr.line(pts, fill=(36, 21, 14, int(255 * end)), width=int(5 * S))
            dec = np.asarray(img).astype(float) / 255
            dec[..., :3] *= dec[..., 3:4]
            pm = over(pm, dec)
            Hc = np.zeros(shape)
            hot = max(0.0, 1 - (i - 2) / 8.0) * end
            for ln in cracks:
                m = max(2, int(len(ln) * min(1, grow * 1.2)))
                for a_, b_ in zip(ln[:m - 1], ln[1:m]):
                    for tt in np.linspace(0, 1, 4, endpoint=False):
                        p = a_ + (b_ - a_) * tt
                        splat(Hc, cx + p[0] * S, cy + p[1] * S, 1.3 * S, 1.3 * S, 0.7 * hot + 0.15 * end)
            splat(Hc, cx, cy, 34 * S, 17 * S, 0.7 * hot)
            pm = over(pm, heat_layer(Hc, 2.4))
        # ---------- vòng ảnh hưởng ~90 + sóng nổ tròn
        Hf = np.zeros(shape)
        if 1 <= i <= 7:
            q = (i - 1) / 6
            r = (30 + 66 * ease_out(q * 1.4)) * S
            Hf += ring_heat(shape, cx, cy, r, (7 - 4 * q) * S, 1.1 * (1 - q) ** 0.8, ry_scale=0.5,
                            noise=np.roll(noise, i * 13, 1), flick=0.5)
            # lưỡi lửa bốc trên vòng
            for a in np.linspace(0, 2 * np.pi, 30, endpoint=False):
                x = cx + np.cos(a) * r
                y = cy + np.sin(a) * r * 0.5
                hgt = (8 + 14 * ((np.sin(a * 5 + i * 1.7) + 1) / 2)) * S * (1 - q)
                splat(Hf, x, y - hgt * 0.5, 4 * S, max(hgt, S) * 0.55, 0.6 * (1 - q))
        if 1 <= i <= 4:
            q = (i - 1) / 3
            splat(Hf, cx, cy - 4 * S, (36 + 40 * q) * S, (26 + 22 * q) * S, 1.5 * (1 - q * 0.75))
        # cột lửa bốc lên
        if 1 <= i <= 9:
            q = (i - 1) / 8
            hh = (60 + 110 * ease_out(q * 1.8)) * S
            wid = (26 - 8 * q) * S
            strength = (1 - q) ** 1.1 * end
            for t in range(9):
                z = t / 8
                yy = cy - hh * z
                wob = 6 * S * np.sin(z * 7 + i * 1.3)
                splat(Hf, cx + wob, yy, wid * (1 - 0.55 * z) * (1 + 0.3 * q), hh / 7, 1.15 * strength * (1 - 0.35 * z))
            # lửa cuộn ở đỉnh cột
            for t in range(6):
                a = t / 6 * 2 * np.pi + i * 0.7
                splat(Hf, cx + np.cos(a) * 18 * S * (0.6 + q), cy - hh + np.sin(a) * 9 * S, 13 * S * (1 - q * 0.5), 10 * S,
                      0.75 * strength)
        # lửa tàn còn liếm trên đất
        if i >= 6:
            q = (i - 6) / 5
            for j in range(9):
                a = j * 2 * np.pi / 9 + 0.4
                x = cx + np.cos(a) * 46 * S
                y = cy + np.sin(a) * 23 * S
                hgt = (14 * (1 - q) + 4 * np.sin(i * 2 + j)) * S
                splat(Hf, x, y - hgt * 0.5, 5 * S, max(hgt, S) * 0.6, 0.6 * (1 - q))
        pm = over(pm, heat_layer(Hf, 2.2))
        # ---------- khói (đặt sau lửa nhưng mờ), từ f5
        if i >= 5:
            img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)
            q = (i - 5) / 6
            for (sx, sy, r, o) in smoke:
                tt = q * 1.2 - o * 0.3
                if tt <= 0:
                    continue
                x = cx + sx * S * (0.6 + tt * 0.5)
                y = cy + (sy - 70 * tt - 20) * S
                rr = r * S * (0.7 + tt * 0.8)
                a = int(130 * np.sin(np.pi * min(1, tt)) * end)
                dr.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=(63, 38, 24, a))
                dr.ellipse([x - rr * 0.55 - rr * 0.2, y - rr * 0.6, x + rr * 0.35, y + rr * 0.1], fill=(94, 59, 38, int(a * 0.8)))
            sm = np.asarray(img.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(3 * S))).astype(float) / 255
            sm[..., :3] *= sm[..., 3:4]
            pm = over(pm, sm)
        # ---------- rồng bổ xuống, tan thành lửa (f0..f2)
        if i <= 2:
            q = i / 2
            # chóp mõm: f0 ở trên-trái tâm, f1 chạm tâm, f2 đã chìm vào lửa
            reach = [-34, 0, 16][i]
            mx_ = cx + np.cos(ang) * reach * S
            my_ = cy - 22 * S + np.sin(ang) * reach * S
            th = 2 * np.pi * i / 8
            dimg = D.warp(th, amp_tail=6, flame_amp=2.5)
            # tan: phần đầu chạm đất tan trước + nhiễu
            hh, ww = dimg.shape[:2]
            uu = np.arange(ww)[None, :] / ww
            thr = [0.0, 0.45, 0.85][i]
            front = np.clip(uu - 0.55, 0, 1) * 1.2       # đầu (phải) tan trước
            keep = np.clip((dis_noise - thr * 1.25 + 0.25 - front * thr) * 6, 0, 1)
            if thr == 0:
                keep = np.ones_like(keep)
            dkeep = dimg * keep[..., None]
            # quầng lửa nơi đang tan
            burn = np.clip(dimg[..., 3] * (1 - keep), 0, 1)
            lay = place(shape, dkeep, mx_, my_, 1.0, ang, anchor=(SNOUT[0] * D.k2, SNOUT[1] * D.k2))
            bl = np.zeros((hh, ww, 4))
            bl[..., 3] = burn
            burn_l = place(shape, bl, mx_, my_, 1.0, ang, anchor=(SNOUT[0] * D.k2, SNOUT[1] * D.k2))[..., 3]
            Hb = ndimage.gaussian_filter(burn_l, 1.5 * S) * (0.55 + 0.6 * noise) + ndimage.gaussian_filter(lay[..., 3], 4 * S) * 0.2
            pm = over(pm, heat_layer(Hb, 2.0))
            pm = over(pm, lay)
        # ---------- chớp nổ (sprite sao) f1..f4
        if 1 <= i <= 4:
            q = (i - 1) / 3
            sc = (0.22 + 0.2 * ease_out(q * 1.5)) * S * 0.5 * 1.15
            a = [1.0, 1.0, 0.75, 0.4][i - 1]
            pm = over(pm, place(shape, burst, cx, cy - 22 * S, sc, 0, banc, sy=sc * 0.95, alpha=a))
        if i == 1:
            Hw = np.zeros(shape)
            splat(Hw, cx, cy - 18 * S, 30 * S, 26 * S, 2.4)
            pm = over(pm, heat_layer(Hw, 2.4))
        # ---------- đá vụn bắn ra
        if 1 <= i <= 8:
            img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)
            age = i - 1
            for (vx, vy, r, poly, rot) in debris:
                t = age / 7 * 0.8
                px = cx + vx * t * S
                py = cy + (vy * t + 170 * t * t) * S - 6 * S
                if py > cy + 40 * S:
                    continue
                a = int(255 * min(1, (8 - age) / 2.5))
                c, s_ = np.cos(rot + age * 0.9), np.sin(rot + age * 0.9)
                pts = [(px + (p[0] * c - p[1] * s_) * r * S, py + (p[0] * s_ + p[1] * c) * r * S) for p in poly]
                dr.polygon(pts, fill=(94, 59, 38, a), outline=(36, 21, 14, a))
                hp = [(px + (p[0] * c - p[1] * s_) * r * S * 0.45 - r * 0.3 * S,
                       py + (p[0] * s_ + p[1] * c) * r * S * 0.45 - r * 0.3 * S) for p in poly]
                dr.polygon(hp, fill=(156, 110, 72, a))
                # mặt nóng đỏ
                dr.ellipse([px - r * 0.3 * S, py - r * 0.3 * S, px + r * 0.3 * S, py + r * 0.3 * S],
                           fill=(255, 122, 42, int(a * max(0, 1 - age / 5))))
            deb = np.asarray(img).astype(float) / 255
            deb[..., :3] *= deb[..., 3:4]
            pm = over(pm, deb)
        # ---------- tàn lửa bắn
        if i >= 1:
            He = np.zeros(shape)
            q = (i - 1) / (n - 1)
            pts = []
            for (a, r, o, sz) in embers:
                tt = q * 1.3 - o
                if tt <= 0 or tt > 1:
                    continue
                x = cx + np.cos(a) * r * S * ease_out(tt)
                y = cy - 20 * S + np.sin(a) * r * S * 0.6 * ease_out(tt) + 60 * S * tt * tt
                pts.append((x, y, (1 - tt), sz))
            _embers(He, pts, 1.6, 1.6)
            pm = over(pm, heat_layer(He, 3.0))
        frames.append(premult_to_rgba(pm))
    return frames, (W, H), 16


# ====================================================================== tụ lực
def hoa_long_tu():
    W = H = 192
    n = 6
    shape = (H * S, W * S)
    cx, cy = W / 2 * S, H / 2 * S     # thân (ngực)
    rng = np.random.default_rng(9)
    streaks = [(rng.uniform(0, 2 * np.pi), rng.uniform(0, 1), rng.uniform(0.7, 1.3)) for _ in range(12)]
    noise = fbm(shape, 3, (6, 12, 24))
    frames = []
    for i in range(n):
        q = i / (n - 1)
        Hf = np.zeros(shape)
        on = min(1, 0.45 + q * 1.3)
        # vòng lửa (elip, nghiêng phối cảnh) co dần vào, xoay; nhiễu chạy theo vòng
        r = (66 - 26 * ease_out(q)) * S
        Hf += ring_heat(shape, cx, cy + 6 * S, r, (2.6 + 1.2 * q) * S, 0.85 * on, ry_scale=0.55,
                        noise=np.roll(noise, i * 23, 1), flick=0.6)
        for j in range(18):
            a = j / 18 * 2 * np.pi + q * 2.2
            x = cx + np.cos(a) * r
            y = cy + 6 * S + np.sin(a) * r * 0.55
            fl = 0.5 + 0.5 * np.sin(j * 1.9 + i * 2.1)
            hgt = (5 + 9 * fl) * S
            back = np.sin(a) < 0
            splat(Hf, x, y - hgt * 0.55, 2.2 * S, hgt * 0.5, 0.45 * fl * on * (0.6 if back else 1))
        # vệt lửa xoắn hút vào tâm (nét liền dạng sao chổi)
        for (a0, o, sz) in streaks:
            p = (q * 1.3 + o) % 1.0
            rr0 = (74 * (1 - p) + 10)
            a = a0 + p * 2.4
            for t in np.linspace(0, 1, 14):
                aa = a - t * 0.75
                r2 = (rr0 + t * 16) * S
                w = (2.2 - 1.6 * t) * S * sz
                splat(Hf, cx + np.cos(aa) * r2, cy + np.sin(aa) * r2 * 0.75, w, w, 0.55 * np.sin(np.pi * p) * (1 - t))
        # ấn lửa ở tâm: vòng nhỏ + 3 nhánh xoáy (tam ba), lõi nhỏ; không che kín mặt
        sr = (13 + 4 * q) * S
        Hf += ring_heat(shape, cx, cy, sr, 1.6 * S, 0.7 * (0.4 + 0.6 * q))
        splat(Hf, cx, cy, 3.5 * S, 3.5 * S, 0.5 + 0.7 * q)
        for j in range(3):
            base = j * 2 * np.pi / 3 + q * 4.0
            for t in np.linspace(0, 1, 16):
                aa = base + t * 2.0
                rr = (3 + 12 * t) * S
                splat(Hf, cx + np.cos(aa) * rr, cy + np.sin(aa) * rr, (1.9 - 1.1 * t) * S, (1.9 - 1.1 * t) * S,
                      0.5 * (1 - t * 0.5) * (0.45 + 0.55 * q))
        lay = heat_layer(Hf, 2.3, 0.92)
        frames.append(premult_to_rgba(lay))
    return frames, (W, H), 16


EFFECTS = {
    "fx_hoa_long_tu": (hoa_long_tu, "normal", "body"),
    "fx_hoa_long_bay": (hoa_long_bay, "normal", "proj"),
    "fx_hoa_long_no": (hoa_long_no, "normal", "foot"),
}
