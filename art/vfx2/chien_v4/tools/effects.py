"""Skill v4 Mãnh Tướng: chém lửa (không rồng). Blend THƯỜNG, lớp trên nhân vật.
Mỗi hàm trả (list frame RGBA thẳng 0..1 ở 2x, (W,H) 1x, fps). Toàn bộ dựng bằng script (0 credit).

Khối chính: `crescent()` = vệt chém lưỡi liềm trong toạ độ cực (tâm, bán kính, góc đầu vệt, độ dài cung),
mép ngoài sáng trắng-vàng, thân cam, mép trong đỏ; vân lửa kéo dọc theo cung; đuôi tan thành tia.
Mọi thứ tính theo thời gian liên tục (không random theo frame) để chuyển động mượt."""
import numpy as np
from scipy import ndimage

from lib import FIRE, S, hx, over, premult_to_rgba, splat

TAU = 2 * np.pi
# dải vàng-lửa cho hào quang Chiến Thần (c_3)
GOLD = np.array([hx(h) for h in (
    "B8321A", "D84A1E", "FF7A2A", "FF9838", "FFB547", "E8C547", "FFD066", "FFE38F", "FFF1B0", "FFFBE8")], float)


PAL = np.unique(np.concatenate([FIRE, GOLD]), axis=0)
LEAD = 42.0   # đạn fx_tram_kich_bay: mép trước lưỡi liềm ở x=170 trong ô 256 (tâm 128) -> lead = 42


def ss(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


# ---------------------------------------------------------------- nhiễu vân lửa (tuần hoàn theo trục dọc)
def streak_tex(seed, n_across=64, n_along=1024, sig=((1.5, 10), (3, 26), (6, 60))):
    rng = np.random.default_rng(seed)
    acc = np.zeros((n_across, n_along))
    amp, tot = 1.0, 0.0
    for s in sig:
        g = ndimage.gaussian_filter(rng.random((n_across, n_along)), s, mode="wrap")
        g = (g - g.mean()) / (g.std() + 1e-9)
        acc += amp * g
        tot += amp
        amp *= 0.6
    acc /= tot
    return np.clip(0.5 + acc * 0.22, 0, 1)


def tex_at(tex, across, along):
    """across 0..1 (cắt ngang vệt), along: số thực, đơn vị = 1 chu kỳ nhiễu dọc (tuần hoàn)."""
    na, nl = tex.shape
    return ndimage.map_coordinates(tex, [np.clip(across, 0, 1) * (na - 1), (along % 1.0) * nl],
                                   order=1, mode="grid-wrap")


def ramp_layer(Hf, ramp, gain=3.2, scale=1.15, amax=1.0):
    t = np.clip(Hf / scale, 0, 1) * (len(ramp) - 1)
    i0 = np.floor(t).astype(int)
    i1 = np.minimum(i0 + 1, len(ramp) - 1)
    f = (t - i0)[..., None]
    rgb = (ramp[i0] * (1 - f) + ramp[i1] * f) / 255
    a = amax * (1 - np.exp(-gain * Hf))
    out = np.zeros(Hf.shape + (4,))
    out[..., :3] = rgb * a[..., None]
    out[..., 3] = a
    return out


# ---------------------------------------------------------------- vệt chém lưỡi liềm
def crescent(shape, cx, cy, R, head, span, width, tex, sgn=1, ky=1.0, tilt=0.0, amp=1.0, flow=0.0,
             dissolve=0.0, peak=0.33, bbox=None, occl=None):
    """Trường nhiệt của 1 vệt chém (toạ độ canvas 2x).
    cx,cy: tâm cung; R: bán kính MÉP NGOÀI; head: góc đầu vệt (rad, hệ toạ độ đã nghiêng/ép); span: độ dài cung (rad);
    width: bề dày lớn nhất (px 2x, theo bán kính); sgn: chiều quét (+1 = góc tăng); ky: ép dọc (phối cảnh);
    flow: dịch vân lửa dọc vệt (để lửa chảy); dissolve 0..1: đuôi tan thành tia, rồi cả vệt.
    occl(xx,yy,phi) -> hệ số (0..1) làm mờ phần cung phía sau người."""
    H, W = shape
    if bbox is None:
        r_ext = R + 4 * S
        y0, y1 = int(max(0, cy - r_ext)), int(min(H, cy + r_ext))
        x0, x1 = int(max(0, cx - r_ext)), int(min(W, cx + r_ext))
    else:
        x0, y0, x1, y1 = bbox
    out = np.zeros(shape)
    if x1 <= x0 or y1 <= y0:
        return out
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    dx, dy = xx - cx, yy - cy
    c, s = np.cos(tilt), np.sin(tilt)
    xr = c * dx + s * dy
    yr = (-s * dx + c * dy) / ky
    r = np.hypot(xr, yr)
    phi = np.arctan2(yr, xr)
    d = ((head - phi) * sgn) % TAU          # 0 tại đầu vệt, tăng dần về đuôi
    u = d / span
    ok = u <= 1.0
    uc = np.clip(u, 0, 1)
    # bề dày: nhọn ở đầu, phình ở ~peak, thon dần về đuôi
    w = width * np.where(uc < peak, np.sqrt(np.clip(uc / peak, 0, 1)) ** 1.0 * (0.25 + 0.75 * ss(uc / peak)),
                         (1 - (uc - peak) / (1 - peak)) ** 0.9)
    w = np.maximum(w, 1e-3)
    t = (R - r) / w                          # 0 = mép ngoài, 1 = mép trong
    n = tex_at(tex, np.clip(t, 0, 1), u * 0.9 + flow)
    n2 = tex_at(tex, np.clip(t * 0.5 + 0.25, 0, 1), u * 2.3 + flow * 1.7 + 0.37)
    # mặt cắt ngang: lõi sáng sát mép ngoài, thân cam, mép trong đỏ mờ; viền đỏ mảnh bên ngoài
    core = 1.25 * np.exp(-((t - 0.10) / 0.22) ** 2)
    body = 0.55 * ss((t + 0.06) / 0.12) * (1 - ss((t - 0.55) / 0.45))
    rim = 0.22 * np.exp(-((t + 0.07) / 0.06) ** 2)
    edge_in = 1 - ss((t - 0.75) / 0.35)
    cross = (core + body) * edge_in + rim
    # dọc vệt: đầu sáng nhất, mờ về đuôi
    along = (0.35 + 0.65 * (1 - uc) ** 0.8) * ss(uc / 0.04 + 0.3)
    tx = 0.55 + 0.9 * n
    # đuôi tan thành tia: ngưỡng nhiễu tăng dần theo u (vân dọc → các sợi rời)
    thr = np.clip((uc - 0.55) / 0.45, 0, 1) * 0.9 + dissolve * 1.1
    tail = ss((n2 - thr + 0.35) / 0.18)
    Hf = amp * cross * along * tx * tail
    Hf = np.where(ok & (t > -0.3) & (t < 1.35), Hf, 0)
    if occl is not None:
        Hf = Hf * occl(xx, yy, phi)
    out[y0:y1, x0:x1] = Hf
    return out


def streak(Hf, p0, p1, w, val, n=None):
    """tia lửa dạng vệt (đầu sáng, đuôi nhọn) từ p0 (đuôi) tới p1 (đầu). toạ độ 2x."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.linalg.norm(p1 - p0)
    k = max(2, int(L / (w * 0.6))) if n is None else n
    for j in range(k + 1):
        f = j / k
        p = p0 + (p1 - p0) * f
        ww = w * (0.35 + 0.65 * f)
        splat(Hf, p[0], p[1], ww, ww, val * (0.25 + 0.75 * f))


class Sparks:
    """Hạt lửa sinh theo thời gian liên tục: (t_sinh, vị trí sinh, vận tốc, tuổi thọ, cỡ). Vị trí tại t theo cản + trọng lực."""

    def __init__(self, items, drag=3.0, grav=160.0):
        self.items = items
        self.drag, self.grav = drag, grav

    def pos(self, it, t):
        tb, p0, v0, life, sz = it
        a = t - tb
        e = (1 - np.exp(-self.drag * a)) / self.drag
        return np.array([p0[0] + v0[0] * e, p0[1] + v0[1] * e + 0.5 * self.grav * a * a])

    def draw(self, Hf, t, ox, oy, val=1.5, w=1.1, tl=0.035, period=None):
        for it in self.items:
            tb, life = it[0], it[3]
            tt = t
            if period is not None:
                tt = tb + ((t - tb) % period)
            a = tt - tb
            if a < 0 or a > life:
                continue
            q = a / life
            fade = (1 - q) ** 1.2 * ss(a / 0.03 + 0.2)
            p1 = self.pos(it, tt)
            p0 = self.pos(it, max(tb, tt - tl))
            streak(Hf, ((ox + p0[0]) * S, (oy + p0[1]) * S), ((ox + p1[0]) * S, (oy + p1[1]) * S),
                   w * S * it[4] * (1 - 0.4 * q), val * fade)


def to_frame(Hf, ramp=FIRE, gain=3.2, base=None):
    lay = ramp_layer(Hf, ramp, gain)
    if base is not None:
        lay = over(base, lay)
    return premult_to_rgba(lay)


# ====================================================================== c_1 Cuồng Phong Trảm
def hoanh_tao():
    """2 vệt lưỡi liềm lửa quét tròn quanh người (2 vòng nghiêng khác nhau), nhanh dần, ~2,4 vòng;
    vòng lửa mờ dưới chân; tia lửa văng tiếp tuyến ra ngoài. Neo: tâm ô = chân người dùng."""
    W = Hh = 384
    n, fps = 16, 16
    shape = (Hh * S, W * S)
    fx, fy = W / 2, Hh / 2                    # chân
    tex = streak_tex(11)
    tex_g = streak_tex(12, 32, 512, ((1, 6), (2, 18)))
    # vòng (tâm dy so với chân, R mép ngoài, ky, nghiêng, bề dày, pha)
    rings = [dict(dy=-38, R=122, ky=0.46, tilt=np.radians(9), w=56, ph=0.0),
             dict(dy=-60, R=110, ky=0.52, tilt=np.radians(-11), w=48, ph=np.pi)]

    def omega(t):  # rad/s, nhanh dần
        return 9.0 + 32.0 * min(t, 0.78)

    def theta(t):  # tích phân omega
        tc = min(t, 0.78)
        return 9.0 * t + 16.0 * tc * tc + 32.0 * 0.78 * max(0.0, t - 0.78)

    def ring_pt(rg, ang, R=None):
        R = rg["R"] if R is None else R
        x, y = np.cos(ang) * R, np.sin(ang) * R * rg["ky"]
        c, s = np.cos(rg["tilt"]), np.sin(rg["tilt"])
        return np.array([c * x - s * y, s * x + c * y + rg["dy"]])

    def occl_for(rg):
        cxp, cyp = fx * S, (fy + rg["dy"]) * S

        def f(xx, yy, phi):
            back = ss(-np.sin(phi) * 3)                       # nửa cung phía sau (phía trên elip)
            body = ss((30 * S - np.abs(xx - fx * S)) / (8 * S)) * ss((yy - (fy - 98) * S) / (10 * S)) \
                * ss(((fy + 4) * S - yy) / (6 * S))
            return 1 - 0.6 * back * body
        return f

    # tia lửa: sinh ở đầu vệt, bay tiếp tuyến + hướng ra ngoài
    rng = np.random.default_rng(21)
    items = []
    for k in range(70):
        tb = rng.uniform(0.06, 0.86)
        rg = rings[k % 2]
        ang = theta(tb) + rg["ph"]
        p = ring_pt(rg, ang, rg["R"] - rng.uniform(0, 14))
        tang = ring_pt(rg, ang + 0.05) - ring_pt(rg, ang - 0.05)
        tang /= np.linalg.norm(tang) + 1e-9
        rad = p - np.array([0, rg["dy"]])
        rad /= np.linalg.norm(rad) + 1e-9
        spd = rng.uniform(180, 380) * (0.6 + 0.6 * tb)
        v = (tang * 0.75 + rad * 0.6) * spd
        items.append((tb, p, v, rng.uniform(0.18, 0.34), rng.uniform(0.7, 1.3)))
    sp = Sparks(items, drag=4.0, grav=120)
    frames = []
    for i in range(n):
        t = (i + 0.5) / fps
        Hf = np.zeros(shape)
        grow = 0.72 + 0.28 * ss(t / 0.22)
        amp = ss(t / 0.12 + 0.15)
        dis = ss((t - 0.70) / 0.28)
        th = theta(t)
        span = float(np.clip(omega(t) * 0.12, 1.3, 3.7)) * (0.55 + 0.45 * ss(t / 0.2))
        # vòng lửa mờ dưới chân (elip phối cảnh), lan ra rồi tắt
        gr = (60 + 54 * ss(t / 0.35)) * S
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
        dxg, dyg = xx - fx * S, (yy - fy * S) / 0.36
        rr = np.hypot(dxg, dyg)
        ang = np.arctan2(dyg, dxg)
        ng = tex_at(tex_g, np.clip(rr / (140 * S), 0, 1), ang / TAU * 3 - t * 1.4)
        band = np.exp(-0.5 * ((rr - gr) / (6 * S)) ** 2) * 0.5 + 0.035 * ss((gr - rr) / (30 * S))
        Hf += band * (0.5 + 0.8 * ng) * ss(t / 0.15) * (1 - ss((t - 0.72) / 0.25))
        for rg in rings:
            Hf += crescent(shape, fx * S, (fy + rg["dy"]) * S, rg["R"] * grow * S, th + rg["ph"], span,
                           rg["w"] * S * (0.7 + 0.3 * grow), tex, sgn=1, ky=rg["ky"], tilt=rg["tilt"],
                           amp=amp, flow=-t * 1.5 + rg["ph"], dissolve=dis, occl=occl_for(rg))
        sp.draw(Hf, t, fx, fy, val=1.6, w=1.15)
        frames.append(to_frame(Hf, FIRE, 3.4))
    return frames, (W, Hh), fps


EFFECTS = {}


# ====================================================================== c_2 Trảm Kích: đạn
def moon(shape, cx, cy, R, phim, T, tex, flow=0.0, amp=1.0):
    """Lưỡi liềm đối xứng dựng đứng, lồi về +x: mép ngoài bán kính R quanh (cx,cy), góc |phi|<=phim, dày T ở đỉnh."""
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    dx, dy = xx - cx, yy - cy
    r = np.hypot(dx, dy)
    phi = np.arctan2(dy, dx)
    q = np.clip(np.abs(phi) / phim, 0, 1)
    ok = np.abs(phi) <= phim
    w = np.maximum(T * np.cos(q * np.pi / 2) ** 0.75, 1e-3)
    t = (R - r) / w
    n = tex_at(tex, np.clip(t, 0, 1), phi / (2 * phim) + 0.5 + flow)
    n2 = tex_at(tex, np.clip(t * 0.4 + 0.3, 0, 1), phi / phim * 0.8 + flow * 2 + 0.41)
    core = 1.3 * np.exp(-((t - 0.10) / 0.24) ** 2)
    body = 0.55 * ss((t + 0.06) / 0.12) * (1 - ss((t - 0.6) / 0.45))
    rim = 0.22 * np.exp(-((t + 0.07) / 0.07) ** 2)
    edge_in = 1 - ss((t - 0.8) / 0.4)
    cross = (core + body) * edge_in + rim
    along = 0.45 + 0.55 * (1 - q) ** 0.7
    tips = ss((n2 - (q - 0.62) * 1.6 + 0.2) / 0.2)   # 2 đầu nhọn tan thành tia
    Hf = amp * cross * along * (0.55 + 0.9 * n) * tips
    return np.where(ok & (t > -0.3) & (t < 1.4), Hf, 0), (r, phi, t, ok, q)


def tram_kich_bay():
    """Đao khí lửa lưỡi liềm dựng đứng, mép trước x=170 (tâm ô 128 → lead 42), cao ~150. Lửa chảy về sau, tia lửa rơi.
    6 frame lặp liền (mọi chuyển động tuần hoàn theo pha i/n)."""
    W, Hh, n, fps = 256, 192, 6, 16
    shape = (Hh * S, W * S)
    R, phim, T = 80.0, np.arcsin(74 / 80), 28.0
    cx, cy = 170 - R, Hh / 2
    tex = streak_tex(31)
    tex_v = streak_tex(32, 64, 512, ((1.2, 8), (2.5, 20)))
    P = n / fps
    rng = np.random.default_rng(33)
    items = []
    for k in range(16):
        ph = rng.uniform(-phim * 0.8, phim * 0.8)
        rr = R - rng.uniform(4, 20)
        p0 = (cx + np.cos(ph) * rr - 128, cy + np.sin(ph) * rr - Hh / 2)
        v = (rng.uniform(-260, -120), np.sin(ph) * rng.uniform(20, 80) + rng.uniform(-20, 30))
        items.append((rng.uniform(0, P), p0, v, rng.uniform(0.18, P * 0.98), rng.uniform(0.7, 1.25)))
    sp = Sparks(items, drag=2.5, grav=260)
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    frames = []
    for i in range(n):
        ph = i / n
        t = ph * P
        Hf, (r, phi, tt, ok, q) = moon(shape, cx * S, cy * S, R * S, phim, T * S, tex, flow=ph)
        # lửa chảy về sau từ mép trong: toạ độ (vị trí dọc lưỡi, khoảng lùi sau mép trong)
        w_in = T * np.cos(np.clip(np.abs(phi) / phim, 0, 1) * np.pi / 2) ** 0.75
        inner_x = cx + np.sqrt(np.maximum((R - w_in) ** 2 - ((yy / S - cy)) ** 2, 0))
        back = inner_x - xx / S                       # px lùi về bên trái của mép trong (cùng hàng)
        across = np.clip((yy / S - (cy - 74)) / 148, 0, 1)
        prof = np.sin(np.pi * across) ** 0.8          # giữa lưỡi lửa dài hơn
        L = 22 + 46 * prof
        nv = tex_at(tex_v, across * 0.5 + 0.25, back / 110.0 - ph)  # trôi sang trái, 1 chu kỳ / vòng lặp
        tongue = np.exp(-np.clip(back, 0, None) / L) * ss(back / 5 + 0.6) * ss((nv - 0.22 - back / (2.6 * L)) / 0.32)
        tongue *= ss((76 - np.abs(yy / S - cy)) / 6) * (back > -2)
        Hf = np.maximum(Hf, 0.7 * tongue * prof ** 0.5 * (0.45 + nv))
        sp.draw(Hf, t, 128, Hh / 2, val=1.2, w=0.8, period=P)
        frames.append(to_frame(Hf, FIRE, 3.4))
    return frames, (W, Hh), fps


# ====================================================================== c_2 Trảm Kích: nổ chữ X
def tram_kich_no():
    W = Hh = 256
    n, fps = 10, 16
    shape = (Hh * S, W * S)
    fx, fy = W / 2, Hh / 2
    X = np.array([fx, fy - 48])
    tex = streak_tex(41)
    R = 150.0
    rngA = 0.9   # rad, ~135 px
    slashes = []
    for k, (deg, sgn, delay) in enumerate(((40, 1, 0.0), (140, -1, 0.05))):
        a = np.radians(deg)
        nrm = np.array([np.sin(a), -np.cos(a)]) if sgn > 0 else np.array([-np.sin(np.pi - a), -np.cos(np.pi - a)])
        C = X - nrm * R
        phx = np.arctan2(nrm[1], nrm[0])
        slashes.append((C, phx, sgn, delay))
    rng = np.random.default_rng(43)
    items = []
    for k in range(46):
        ang = rng.uniform(0, TAU)
        spd = rng.uniform(140, 380)
        items.append((rng.uniform(0.07, 0.16), X - [fx, fy] + rng.normal(0, 4, 2), (np.cos(ang) * spd, np.sin(ang) * spd - 60),
                      rng.uniform(0.2, 0.42), rng.uniform(0.7, 1.3)))
    sp = Sparks(items, drag=4.5, grav=420)
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    frames = []
    for i in range(n):
        t = (i + 0.5) / fps
        Hf = np.zeros(shape)
        for (C, phx, sgn, dl) in slashes:
            tl = t - dl
            if tl <= 0:
                continue
            pr = ss(tl / 0.11)
            head = phx + sgn * (-rngA / 2 + rngA * (0.15 + 0.85 * pr))
            span = rngA * (0.15 + 0.85 * pr)
            flash = 1.0 + 0.6 * np.exp(-((tl - 0.13) / 0.05) ** 2)
            dis = ss((tl - 0.2) / 0.32)
            Hf += crescent(shape, C[0] * S, C[1] * S, R * S, head, span, 15 * S * (0.7 + 0.3 * pr), tex, sgn=sgn,
                           amp=flash, flow=-tl * 2, dissolve=dis, peak=0.45)
        # chớp sáng tâm chữ X
        fl = np.exp(-((t - 0.13) / 0.06) ** 2)
        splat(Hf, X[0] * S, X[1] * S, 8 * S, 8 * S, 1.3 * fl)
        splat(Hf, X[0] * S, X[1] * S, 26 * S, 2.2 * S, 1.0 * fl, np.radians(40))
        splat(Hf, X[0] * S, X[1] * S, 26 * S, 2.2 * S, 1.0 * fl, np.radians(140))
        # sóng nhỏ dưới chân
        rr = np.hypot(xx - fx * S, (yy - fy * S) / 0.38)
        gr = (16 + 46 * ss((t - 0.08) / 0.35)) * S
        Hf += 0.55 * np.exp(-0.5 * ((rr - gr) / (4 * S)) ** 2) * ss((t - 0.08) / 0.06) * (1 - ss((t - 0.3) / 0.3))
        sp.draw(Hf, t, fx, fy, val=1.6, w=1.1)
        frames.append(to_frame(Hf, FIRE, 3.4))
    return frames, (W, Hh), fps


# ====================================================================== c_2 Trảm Kích: vung đao (tụ lực)
def tram_kich_tu():
    W = Hh = 192
    n, fps = 4, 16
    shape = (Hh * S, W * S)
    cx, cy = W / 2, Hh / 2          # thân (chân + (0,-48))
    tex = streak_tex(51)
    rng = np.random.default_rng(53)
    items = []
    for k in range(18):
        ang = rng.uniform(0, TAU)
        p = (np.cos(ang) * 60, np.sin(ang) * 60 * 0.55 - 6)
        items.append((rng.uniform(0.05, 0.16), p, (np.cos(ang) * 180, np.sin(ang) * 100 - 40),
                      rng.uniform(0.1, 0.18), rng.uniform(0.7, 1.2)))
    sp = Sparks(items, drag=3, grav=200)
    frames = []
    for i in range(n):
        t = (i + 0.5) / fps
        Hf = np.zeros(shape)
        pr = ss(t / 0.2)
        head = np.radians(-150) + pr * np.radians(330)
        span = np.radians(60 + 170 * pr)
        dis = ss((t - 0.17) / 0.1)
        Hf += crescent(shape, cx * S, (cy - 6) * S, 66 * S, head, span, 22 * S, tex, sgn=1, ky=0.55,
                       tilt=np.radians(-14), amp=1.1, flow=-t * 3, dissolve=dis, peak=0.3)
        sp.draw(Hf, t, cx, cy, val=1.5, w=1.0)
        frames.append(to_frame(Hf, FIRE, 3.4))
    return frames, (W, Hh), fps


# ====================================================================== c_3 Chiến Thần Giáng Lâm (lặp)
def thiet_bich():
    """Hào quang vàng-lửa: cột sáng + tia vàng phóng lên từ chân, lưỡi lửa vàng hai bên người, vòng sáng dưới chân,
    mảnh sáng bay lên. 12 frame lặp liền (mọi thứ tuần hoàn theo pha). Neo: thân (tâm ô = chân + (0,-48))."""
    W = Hh = 256
    n, fps = 12, 16
    shape = (Hh * S, W * S)
    fx, fy = W / 2, Hh / 2 + 48     # chân trong ô
    P = n / fps
    tex_v = streak_tex(61, 64, 512, ((1.0, 7), (2.2, 18), (4, 40)))
    tex_g = streak_tex(62, 32, 512, ((1, 6), (2, 18)))
    rng = np.random.default_rng(63)
    rays = []
    for k in range(22):
        x = rng.uniform(-62, 62)
        rays.append((x, rng.uniform(0, 1), rng.uniform(1.0, 2.0) * (1 if k % 3 else 2), rng.uniform(40, 110),
                     rng.uniform(0.8, 1.6), rng.uniform(110, 175)))
    items = []
    for k in range(40):
        x = rng.normal(0, 34)
        items.append((rng.uniform(0, P), (x, rng.uniform(-6, 4)), (x * 0.4 + rng.uniform(-15, 15), -rng.uniform(140, 260)),
                      rng.uniform(0.35, P * 0.98), rng.uniform(0.6, 1.2)))
    sp = Sparks(items, drag=1.2, grav=-40)
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    X = xx / S - fx
    Y = fy - yy / S                  # chiều cao trên chân
    ax = np.abs(X)
    # vùng mặt/thân người: giảm che (người cao ~70-100 px)
    body = ss((22 - ax) / 8) * ss((Y - 4) / 10) * ss((100 - Y) / 10)
    frames = []
    for i in range(n):
        ph = i / n
        t = ph * P
        Hf = np.zeros(shape)
        # lưỡi lửa vàng hai bên người, cuộn lên (vân trôi lên 1 chu kỳ / vòng lặp)
        lobe = np.exp(-0.5 * ((ax - 40) / 17) ** 2)
        hmax = 70 + 55 * np.exp(-0.5 * ((ax - 36) / 14) ** 2)
        nv = tex_at(tex_v, np.clip((X + 80) / 160, 0, 1), Y / 140.0 - ph)
        flame = lobe * ss((hmax - Y) / 30 + (nv - 0.5) * 2.2) * ss(Y / 6 + 0.5) * (0.5 + nv)
        Hf += 0.62 * flame
        # cột sáng mềm sau lưng (rất nhạt ở giữa để không che mặt)
        Hf += 0.09 * np.exp(-0.5 * (X / 40) ** 2) * ss((150 - Y) / 60) * ss(Y / 8 + 0.3) * (0.6 + 0.6 * nv)
        # tia vàng phóng lên
        for (x0, o, sp_, L, w, top) in rays:
            p = (ph * sp_ + o) % 1.0
            head_y = -10 + p * top
            tail_y = max(-2.0, head_y - L * (0.4 + 0.6 * p))
            a = np.sin(np.pi * p) ** 0.7 * (0.3 if abs(x0) < 22 else 0.85)
            xx0 = x0 + 3 * np.sin(TAU * (p + o))
            streak(Hf, ((fx + xx0) * S, (fy - tail_y) * S), ((fx + xx0) * S, (fy - head_y) * S), w * S, 1.25 * a)
        # vòng sáng dưới chân (xoay)
        rr = np.hypot(X, Y / 0.36)
        ang = np.arctan2(-Y / 0.36, X)
        ng = tex_at(tex_g, np.clip(rr / 90, 0, 1), ang / TAU * 3 - ph)
        Hf += (0.75 * np.exp(-0.5 * ((rr - 56) / 4.0) ** 2) + 0.35 * np.exp(-0.5 * ((rr - 44) / 2.5) ** 2)) * (0.55 + 0.8 * ng)
        Hf += 0.10 * ss((52 - rr) / 20)
        sp.draw(Hf, t, fx, fy, val=1.6, w=1.0, period=P)
        Hf *= 1 - 0.7 * body
        frames.append(to_frame(Hf, GOLD, 3.0))
    return frames, (W, Hh), fps


EFFECTS["fx_hoanh_tao"] = (hoanh_tao, "normal", "foot_hero")
EFFECTS["fx_tram_kich_bay"] = (tram_kich_bay, "normal", "proj")
EFFECTS["fx_tram_kich_no"] = (tram_kich_no, "normal", "foot")
EFFECTS["fx_tram_kich_tu"] = (tram_kich_tu, "normal", "body")
EFFECTS["fx_thiet_bich"] = (thiet_bich, "normal", "body")
