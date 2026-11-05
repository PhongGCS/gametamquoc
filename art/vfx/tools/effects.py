"""
art/vfx/tools/effects.py — 18 hiệu ứng kỹ năng (YEU_CAU_SPRITE §5), vẽ procedural.

Mỗi hàm fx(i, cv) vẽ frame i vào Canvas cv (toạ độ 1x). Tham số ngẫu nhiên luôn sinh lại từ
seed cố định để mọi frame dùng cùng "cảnh". Hiệu ứng lặp chỉ phụ thuộc pha 2π·i/n -> liền mạch.

Neo (client/scripts/fx.gd + sprite_sheet.gd.draw_fx): game vẽ TÂM Ô tại điểm neo.
  - ground: tâm ô = chân (người dùng / điểm đích)
  - body:   tâm ô = chân + (0,-48)  -> trong ô 192 chân nằm ở y = 144
  - proj:   tâm ô bay từ người dùng tới mục tiêu, ảnh hướng sang phải, game xoay theo hướng bay
"""

import math

import numpy as np
from scipy import ndimage

from vfx_lib import ease_out

TAU = 2 * math.pi
FONT_CJK = "/System/Library/Fonts/STHeiti Medium.ttc"


def arc_pts(cx, cy, rx, ry, a0, a1, n=48):
    t = np.radians(np.linspace(a0, a1, n))
    return np.c_[cx + rx * np.cos(t), cy + ry * np.sin(t)], t


def jagged(rng, x0, y0, ang, step, n, jit):
    pts = [(x0, y0)]
    a = ang
    for _ in range(n):
        a += rng.uniform(-jit, jit)
        x0 += step * math.cos(a)
        y0 += step * math.sin(a)
        pts.append((x0, y0))
    return np.array(pts)


def crack_set(seed, cx, cy, count, r0, step, nseg, ry=1.0):
    rng = np.random.default_rng(seed)
    cracks = []
    for k in range(count):
        ang = TAU * k / count + rng.uniform(-0.25, 0.25)
        p = jagged(rng, cx + r0 * math.cos(ang), cy + r0 * math.sin(ang) * ry, ang, step * rng.uniform(0.8, 1.2), nseg, 0.45)
        p[:, 1] = cy + (p[:, 1] - cy) * ry
        cracks.append(p)
        if rng.random() < 0.6:
            j = int(rng.integers(2, nseg - 1))
            b = jagged(rng, *p[j], ang + rng.choice([-0.7, 0.7]), step * 0.7, nseg // 2, 0.4)
            cracks.append(b)
    return cracks


def draw_cracks(cv, cracks, grow, a_core, a_glow, w_core=1.6, w_glow=6.0):
    for p in cracks:
        n = len(p)
        m = max(2, int(round(n * grow)))
        if grow <= 0:
            continue
        q = p[:m]
        taper = np.linspace(1.0, 0.35, len(q))
        cv.stroke(q, w_glow * taper, a_glow * taper)
        cv.stroke(q, w_core * taper, a_core * taper)


# ---------------------------------------------------------------- 1. fx_slash
def fx_slash(i, cv):
    cx, cy = 70, 96
    R = [58, 58, 58, 62, 66][i]
    spans = [(-84, -60), (-82, 12), (-78, 78), (-28, 84), (24, 86)]
    inten = [0.7, 1.3, 1.65, 0.85, 0.38]
    wmax = [3, 8, 11, 7, 4]
    a0, a1 = spans[i]
    pts, t = arc_pts(cx, cy, R, R, a0, a1, 44)
    s = np.linspace(0, 1, len(pts))
    prof = np.sin(np.pi * s) ** 0.6
    w = 0.6 + wmax[i] * prof * (0.4 + 0.6 * s)
    a = inten[i] * (0.35 + 0.65 * s) * np.maximum(prof, 0.15)
    cv.stroke(pts, w * 3.0, a * 0.16)
    cv.stroke(pts, w, a)
    p2, _ = arc_pts(cx, cy, R + w.max() * 0.25, R + w.max() * 0.25, a0, a1, 44)
    cv.stroke(p2, 0.5 + 0.3 * w, a * 0.55)
    p3, _ = arc_pts(cx, cy, R - 13, R - 13, a0 + 10, a1, 30)
    s3 = np.linspace(0, 1, len(p3))
    cv.stroke(p3, 0.5 + 2.5 * np.sin(np.pi * s3), inten[i] * 0.3 * np.sin(np.pi * s3))
    if i in (2, 3, 4):
        rng = np.random.default_rng(11)
        for k in range(6):
            ang = math.radians(a1 - rng.uniform(0, 40))
            rr = R + 6 + (i - 1) * rng.uniform(5, 10)
            cv.blob(cx + rr * math.cos(ang), cy + rr * math.sin(ang), 1.6, inten[i] * 0.7)


# ---------------------------------------------------------------- 2. fx_hoanh_tao (256, ground)
def fx_hoanh_tao(i, cv):
    cx, cy, rx, ry = 128, 102, 104, 46
    arcs = [(18, 48, 3, 0.7), (40, 170, 9, 1.2), (120, 300, 12, 1.55), (240, 420, 12, 1.55),
            (360, 520, 9, 1.1), (470, 560, 5, 0.6), None, None]
    full = [0, 0, 0, 0.1, 0.25, 0.22, 0.14, 0.06][i]
    if full:
        cv.ring(cx, cy, rx, 3.0, full, ry_scale=ry / rx)
    if arcs[i]:
        a0, a1, wm, inten = arcs[i]
        pts, t = arc_pts(cx, cy, rx, ry, a0, a1, 60)
        s = np.linspace(0, 1, len(pts))
        depth = 0.62 + 0.38 * (np.sin(t) + 1) / 2
        prof = np.sin(np.pi * np.clip(s * 0.9 + 0.1, 0, 1)) ** 0.5 * s ** 0.7
        w = 0.6 + wm * prof
        a = inten * depth * np.maximum(prof, 0.08)
        cv.stroke(pts, w * 2.8, a * 0.17)
        cv.stroke(pts, w, a)
        p2, _ = arc_pts(cx, cy, rx + 3, ry + 2, a0, a1, 60)
        cv.stroke(p2, 0.6 + 0.3 * w, a * 0.5)
        if i == 0:
            cv.blob(cx + rx * math.cos(math.radians(48)), cy + ry * math.sin(math.radians(48)), 5, 0.9)
    gr = [None, None, 40, 70, 94, 110, 116, 118][i]
    if gr:
        ga = [0, 0, 0.75, 0.6, 0.45, 0.3, 0.17, 0.07][i]
        cv.ring(128, 128, gr, 3.2, ga)
        cv.ring(128, 128, gr - 5, 8, ga * 0.25)
    if 3 <= i <= 6:
        rng = np.random.default_rng(21)
        for k in range(14):
            ang = rng.uniform(0, TAU)
            rr = 40 + (i - 2) * rng.uniform(14, 22)
            cv.blob(128 + rr * math.cos(ang), 128 + rr * math.sin(ang) * 0.9, 1.8, (7 - i) * 0.2)


# ---------------------------------------------------------------- 3. fx_dot_kich (192, body, CÓ HƯỚNG: lướt sang phải)
# Điểm va chạm (mục tiêu) = tâm ô (96,96); vệt lướt + bụi ở phía sau (bên trái), tia va chạm phía trước (bên phải).
def fx_dot_kich(i, cv):
    cx, cy = 96, 96
    rng = np.random.default_rng(31)
    lanes = [(-13, 0.55), (-6, 0.85), (0, 1.0), (6, 0.85), (13, 0.55)]
    # vệt lướt (đầu vệt chạy từ trái vào tâm)
    head = [52, 90, 94, 94, 94, 94][i]
    tail = [10, 12, 30, 56, 74, 86][i]
    sa = [0.55, 1.2, 1.05, 0.65, 0.3, 0.1][i]
    for k, (dy, w) in enumerate(lanes):
        t0 = tail + rng.uniform(0, 14) * (1 if k % 2 else 0.4)
        h0 = head - abs(dy) * 0.8
        if h0 - t0 < 4:
            continue
        cv.stroke([(t0, cy + dy), (h0, cy + dy)], [0.4, 1.0 + 2.2 * w], [0.0, sa * w])
    cv.stroke([(max(4, tail - 6), cy), (head, cy)], [1.0, 9.0], [0.0, sa * 0.22])
    # bụi cuộn sau lưng
    if i >= 1:
        k = (i - 1) / 4
        da = [0, 0.5, 0.55, 0.45, 0.3, 0.12][i]
        for j in range(7):
            x = 82 - j * 11 - 8 * k
            if x < 14:
                continue
            y = cy + rng.uniform(-6, 6) + (j % 2 * 2 - 1) * 6 * k
            r = 6 + 8 * k + j * 0.6
            cv.blob(x, y, r, da * (1 - j / 9), ry=r * 0.7)
    # va chạm ở tâm, tia bắn về phía trước (hình nón sang phải)
    if i == 0:
        cv.blob(cx, cy, 5, 0.6)
    core = [0, 1.0, 1.9, 0.9, 0.35, 0.1][i]
    cv.blob(cx + 2, cy, [0, 9, 15, 11, 8, 6][i], core)
    rays = [(rng.uniform(-1.15, 1.15), rng.uniform(0.7, 1.15)) for _ in range(9)]
    rays += [(math.pi + rng.uniform(-0.5, 0.5), rng.uniform(0.3, 0.45)) for _ in range(2)]
    if i in (2, 3, 4):
        r0 = [0, 0, 8, 22, 36][i]
        r1 = [0, 0, 60, 78, 86][i]
        aa = [0, 0, 1.45, 0.9, 0.4][i]
        ww = [0, 0, 3.8, 2.4, 1.4][i]
        for ang, l in rays:
            p0 = (cx + r0 * l * math.cos(ang), cy + r0 * l * math.sin(ang))
            p1 = (cx + r1 * l * math.cos(ang), cy + r1 * l * math.sin(ang))
            cv.stroke([p0, p1], [ww, 0.5], [aa, aa * 0.25])
    if i in (2, 3, 4):
        rr = [0, 0, 26, 42, 54][i]
        cv.ring(cx, cy, rr, 2.6, [0, 0, 0.95, 0.55, 0.22][i],
                mod=lambda t: np.clip(np.cos(t), 0, 1) ** 1.5)
    if i in (3, 4, 5):
        rng2 = np.random.default_rng(32)
        for j in range(10):
            ang = rng2.uniform(-1.0, 1.0)
            rr = 20 + (i - 2) * rng2.uniform(16, 24)
            if cx + rr * math.cos(ang) > 184:
                continue
            cv.blob(cx + rr * math.cos(ang), cy + rr * math.sin(ang), 1.5, 1.0 - 0.25 * (i - 2))


# ---------------------------------------------------------------- 4. fx_thiet_bich (192, body, lặp 8)
def fx_thiet_bich(i, cv):
    ph = TAU * i / 8
    cx, cy = 96, 94
    rx, ry = 58 * (1 + 0.02 * math.sin(ph)), 68 * (1 + 0.02 * math.sin(ph))
    dx = (cv.X - cx) / rx
    dy = (cv.Y - cy) / ry
    rr = np.sqrt(dx * dx + dy * dy)
    inside = 1 / (1 + np.exp((rr - 1) * 60))
    rim = np.exp(-((rr - 1) * rx / 3.2) ** 2)
    fres = inside * np.clip(rr, 0, 1) ** 4
    # lưới lục giác mờ (3 hướng)
    lat = 0
    for k in range(3):
        a = k * math.pi / 3 + 0.2
        u = ((cv.X - cx) * math.cos(a) + (cv.Y - cy) * math.sin(a)) / 13.0
        lat = lat + np.exp(-(np.abs(np.sin(math.pi * u)) / 0.12) ** 2)
    ang = np.arctan2(dy, dx)
    shine = np.exp(-(np.angle(np.exp(1j * (ang - (ph - math.pi / 2)))) / 0.45) ** 2)
    cv.L += 0.55 * rim + 0.28 * fres + 0.05 * inside + 0.07 * lat * inside * np.clip(rr, 0, 1) ** 2
    cv.L += 0.9 * shine * rim + 0.18 * shine * fres
    # đỉnh khiên lấp lánh
    cv.blob(cx - 22, cy - 46, 4, 0.5 + 0.25 * math.cos(ph))
    # 3 hạt sáng bay vòng quanh eo
    for j in range(3):
        a = ph + TAU * j / 3
        front = (math.sin(a) + 1) / 2
        x, y = cx + 64 * math.cos(a), 118 + 16 * math.sin(a)
        cv.blob(x, y, 2.6, 0.5 + 0.9 * front)
        for b in range(1, 6):
            ab = a - b * 0.12
            cv.blob(cx + 64 * math.cos(ab), 118 + 16 * math.sin(ab), 2.0, (0.25 + 0.45 * front) * (1 - b / 6))
    # vòng dưới chân
    cv.ring(96, 144, 46, 2.2, 0.35 + 0.1 * math.cos(ph), ry_scale=0.32)


# ---------------------------------------------------------------- 5. fx_ba_vuong (384, ground, lửa)
def fx_ba_vuong(i, cv):
    C = 192
    cracks = crack_set(51, C, C, 10, 14, 17, 8)
    if i == 0:
        cv.blob(C, C, 22, 0.75)
        rng = np.random.default_rng(52)
        for k in range(12):
            a = rng.uniform(0, TAU)
            r = rng.uniform(40, 70)
            p0 = (C + r * math.cos(a), C + r * math.sin(a))
            p1 = (C + r * 0.6 * math.cos(a), C + r * 0.6 * math.sin(a))
            cv.stroke([p0, p1], [0.6, 1.5], [0.2, 0.7])
        return
    flash = [0, 2.2, 1.1, 0.6, 0.35, 0.2, 0.12, 0.08, 0.04, 0.0][i]
    cv.blob(C, C, 34, flash)
    cv.blob(C, C, 14, flash * 0.8)
    disk = [0, 0.18, 0.16, 0.13, 0.11, 0.08, 0.06, 0.04, 0.025, 0.01][i]
    cv.disk(C, C, 40 + 135 * ease_out((i - 1) / 4), disk, soft=10)
    for lag, amp in ((0, 1.0), (2, 0.65)):
        k = (i - 1 - lag) / 6
        if 0 <= k <= 1:
            r = 36 + 144 * ease_out(k)
            w = 11 - 7 * k
            a = amp * (1.5 - 1.25 * k)
            cv.ring(C, C, r, w * 2.2, a * 0.22)
            cv.ring(C, C, r, w, a)
            cv.ring(C, C, r + w * 0.4, w * 0.3, a * 0.6)
    grow = min(1.0, i / 3)
    fade = [0, 1, 1, 1, 0.95, 0.8, 0.6, 0.42, 0.26, 0.1][i]
    draw_cracks(cv, cracks, grow, 1.45 * fade, 0.45 * fade, 2.0, 7.0)
    rng = np.random.default_rng(53)
    for k in range(26):
        a = rng.uniform(0, TAU)
        sp = rng.uniform(9, 17)
        t = i - 1
        r = 20 + sp * t
        lift = 6 * t - 0.9 * t * t
        if r > 170:
            continue
        cv.blob(C + r * math.cos(a), C + r * math.sin(a) - lift * rng.uniform(1, 3), 2.2, max(0, 1.1 - 0.12 * t))


# ---------------------------------------------------------------- 6. fx_phu_chu (64, proj, lặp 4)
def fx_phu_chu(i, cv):
    ph = TAU * i / 4
    cx, cy = 38, 32
    ang = math.radians(7 * math.sin(ph))
    flut = 1 + 0.08 * math.cos(ph)
    hw, hh = 12, 6.5 * flut
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    # đuôi sáng + hạt bay lùi (tuần hoàn)
    cv.stroke([(cx - 8, cy), (8, cy)], [4.5, 1.5], [0.55, 0.0])
    cv.stroke([(cx - 8, cy), (12, cy)], [1.4, 0.5], [0.8, 0.05])
    for j in range(4):
        u = ((j / 4) + i / 4) % 1
        x = cx - 14 - u * 36
        y = cy + 6 * math.sin(TAU * (u + j * 0.37))
        cv.blob(x, y, 1.6, 0.9 * (1 - u))
    cv.blob(cx, cy, 15, 0.22)
    cv.poly([tr(-hw, -hh), tr(hw, -hh), tr(hw, hh), tr(-hw, hh)], 0.8, blur=0.4)
    # chữ bùa (nét lõi) dọc thân bùa
    cv.stroke([tr(-9, 0), tr(-3, -2.5), tr(2, 2.5), tr(8, 0)], 0.8, 0.75)
    cv.stroke([tr(-5, -4), tr(-5, 4)], 0.7, 0.55)
    cv.stroke([tr(5, -4), tr(5, 4)], 0.7, 0.55)
    cv.stroke([tr(hw, -hh), tr(hw, hh)], 1.0, 0.5)


# ---------------------------------------------------------------- 7. fx_hoa_ke (256, ground, lửa)
def flame(cv, cx, by, h, w, a, phase, sway=0.6):
    if h < 1 or a <= 0:
        return
    W = cv.win(cx - 3 * w - h * 0.3, by - h - 4, cx + 3 * w + h * 0.3, by + w)
    if W is None:
        return
    X, Y = cv.X[W], cv.Y[W]
    v = (by - Y) / h
    vc = np.clip(v, 0, 1)
    hw = w * (1 - vc) ** 0.75 + 0.6
    sx = w * sway * np.sin(vc * 3.2 + phase) * vc
    base = np.where(v < 0, np.exp(-(v / 0.12) ** 2), 1.0)
    val = a * np.exp(-((X - cx - sx) / hw) ** 2) * (1 - vc) ** 0.55 * base * (v < 1)
    cv.L[W] += val


def fx_hoa_ke(i, cv):
    C = 128
    nz = cv.noise(5, 700 + i)
    rng = np.random.default_rng(71)
    spots = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(40)]
    spots = [(x * 92, y * 56) for x, y in spots if x * x + y * y <= 1][:16]
    hts = [rng.uniform(0.6, 1.0) for _ in spots]
    burn = [0.12, 0.2, 0.26, 0.28, 0.28, 0.26, 0.22, 0.17, 0.11, 0.05][i]
    cv.disk(C, C, 22 + 74 * ease_out(i / 3), burn, soft=8, ry_scale=0.62)
    L0 = cv.L.copy()
    if i == 0:
        cv.blob(C, C - 4, 10, 0.9)
        cv.ring(C, C, 30, 3, 0.45, ry_scale=0.6)
    col_h = [0, 92, 120, 104, 78, 50, 26, 0, 0, 0][i]
    col_w = [0, 13, 17, 16, 14, 11, 8, 0, 0, 0][i]
    if col_h:
        a = [0, 1.5, 1.7, 1.5, 1.25, 1.0, 0.8, 0, 0, 0][i]
        flame(cv, C, C + 4, col_h, col_w * 1.6, a * 0.35, i * 1.3, 0.2)
        flame(cv, C, C + 2, col_h, col_w, a, i * 1.3 + 0.5, 0.35)
        flame(cv, C - col_w * 0.7, C + 4, col_h * 0.7, col_w * 0.6, a * 0.7, i * 1.7 + 2, 0.5)
        flame(cv, C + col_w * 0.7, C + 4, col_h * 0.65, col_w * 0.6, a * 0.7, i * 1.1 + 4, 0.5)
        cv.blob(C, C, 20, a * 0.5, ry=10)
    gf = [0, 0.15, 0.45, 0.75, 0.95, 1.0, 0.9, 0.7, 0.45, 0.2][i]
    for k, ((dx, dy), hs) in enumerate(zip(spots, hts)):
        reach = ease_out(i / 4) * 1.05
        if math.hypot(dx / 92, dy / 56) > reach:
            continue
        h = 34 * hs * gf * (0.75 + 0.25 * math.sin(i * 2.1 + k))
        flame(cv, C + dx, C + dy + 2, h, 6 * (0.6 + 0.4 * gf), 1.05 * gf, i * 1.9 + k, 0.6)
    # tàn lửa bay lên
    if i >= 3:
        for k in range(12):
            x = C + rng.uniform(-80, 80)
            y0 = C + rng.uniform(-30, 30)
            y = y0 - (i - 3) * rng.uniform(9, 14) - 10
            cv.blob(x, y, 1.6, 0.9 * (1 - (i - 3) / 7))
    add = cv.L - L0
    cv.L = L0 + add * (0.55 + 0.75 * nz)


# ---------------------------------------------------------------- 8. fx_loi_kich (128×256, ground ở y=128)
def bolt_path(seed, x_top, x_bot, y_top, y_bot, depth=6, disp=26):
    rng = np.random.default_rng(seed)
    pts = [(x_top, y_top), (x_bot, y_bot)]
    d = disp
    for _ in range(depth):
        new = [pts[0]]
        for p, q in zip(pts[:-1], pts[1:]):
            m = ((p[0] + q[0]) / 2 + rng.uniform(-d, d), (p[1] + q[1]) / 2)
            new += [m, q]
        pts = new
        d *= 0.55
    return np.array(pts), rng


def draw_bolt(cv, seed, a, w=2.0):
    x_top = 64 + np.random.default_rng(seed + 99).uniform(-14, 14)
    pts, rng = bolt_path(seed, x_top, 64, 2, 126)
    cv.stroke(pts, w * 5, a * 0.25)
    cv.stroke(pts, w * 2.2, a * 0.55)
    cv.stroke(pts, w, a)
    for b in range(3):
        j = int(rng.integers(10, len(pts) - 20))
        p = pts[j]
        side = rng.choice([-1, 1])
        bp, _ = bolt_path(seed * 7 + b, p[0], p[0] + side * rng.uniform(16, 30), p[1], p[1] + rng.uniform(22, 40), 4, 8)
        s = np.linspace(1, 0.2, len(bp))
        cv.stroke(bp, w * 1.8 * s, a * 0.35 * s)
        cv.stroke(bp, w * 0.6 * s, a * 0.8 * s)


def fx_loi_kich(i, cv):
    G = 128
    cv.blob(64, 4, 34, [0.45, 0.6, 0.5, 0.35, 0.18, 0.06][i], ry=10)
    if i == 0:
        cv.blob(64, G, 14, 0.5, ry=6)
        pts, _ = bolt_path(5, 70, 64, 2, 60, 5, 12)
        s = np.linspace(1, 0.1, len(pts))
        cv.stroke(pts, 1.2 * s + 0.3, 0.6 * s)
    if i in (1, 2, 3):
        draw_bolt(cv, [0, 101, 202, 101][i], [0, 1.7, 1.5, 0.75][i], [0, 2.2, 2.0, 1.4][i])
    imp = [0, 1.8, 1.4, 0.8, 0.45, 0.15][i]
    cv.blob(64, G - 4, 16, imp)
    cv.blob(64, G, 30, imp * 0.35, ry=12)
    if i >= 2:
        cv.ring(64, G, [0, 0, 20, 32, 42, 48][i], 2.5, [0, 0, 1.0, 0.6, 0.3, 0.12][i], ry_scale=0.45)
    if i >= 2:
        rng = np.random.default_rng(81)
        for k in range(12):
            a = rng.uniform(math.pi, TAU)
            sp = rng.uniform(10, 16)
            t = i - 1
            x = 64 + math.cos(a) * sp * t
            y = G + math.sin(a) * sp * t * 0.8 + 2.2 * t * t
            if 0 < x < 128:
                cv.stroke([(x, y), (x - math.cos(a) * 5, y - math.sin(a) * 5)], 0.9, 1.2 - 0.25 * t)


# ---------------------------------------------------------------- 9. fx_hoi_xuan (192, body)
def leaf(cv, x, y, size, ang, a):
    t = np.linspace(0, math.pi, 10)
    up = [(size * math.cos(tt), -0.38 * size * math.sin(tt)) for tt in t]
    dn = [(size * math.cos(tt), 0.38 * size * math.sin(tt)) for tt in t[::-1]]
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in up + dn]
    cv.poly(pts, a * 0.45, blur=0.35)
    cv.stroke([(x - size * ca, y - size * sa), (x + size * ca, y + size * sa)], 0.55, a * 0.55)


def fx_hoi_xuan(i, cv):
    fy = 144
    env = [0.5, 1.0, 1.0, 1.0, 0.9, 0.7, 0.45, 0.2][i]
    cv.ring(96, fy, 26 + 30 * ease_out(i / 4), 2.4, [0.9, 1.0, 0.8, 0.6, 0.45, 0.3, 0.16, 0.06][i], ry_scale=0.32)
    cv.blob(96, fy - 4, 30, 0.35 * env, ry=10)
    cv.blob(96, 92, 40, 0.18 * env, ry=56)
    rng = np.random.default_rng(91)
    for k in range(11):
        x0 = 96 + rng.uniform(-42, 42)
        sp = rng.uniform(9, 14)
        d = rng.uniform(0, 2)
        t = i - d
        if t < 0:
            continue
        y = fy - 6 - sp * t
        if y < 18:
            continue
        x = x0 + 6 * math.sin(t * 1.3 + k)
        ang = rng.uniform(0, TAU) + t * 0.6
        a = (1.0 if t < 5 else max(0, (7.5 - t) / 2.5)) * min(1, t + 0.4)
        leaf(cv, x, y, rng.uniform(6, 8.5), ang, a)
    for k in range(16):
        x = 96 + rng.uniform(-50, 50)
        sp = rng.uniform(8, 16)
        t = i - rng.uniform(0, 3)
        if t < 0:
            continue
        y = fy - sp * t
        if y < 14:
            continue
        cv.blob(x, y, 1.6, 1.2 * min(1, t) * env)
        cv.stroke([(x, y), (x, y + 6)], 0.7, 0.4 * env)


# ---------------------------------------------------------------- 10. fx_bat_tran (384, ground)
TRIGRAMS = [0b111, 0b110, 0b101, 0b100, 0b011, 0b010, 0b001, 0b000]


def fx_bat_tran(i, cv):
    C = 192
    appear = [0.25, 0.6, 1.0, 1, 1, 1, 1, 1, 1, 1, 1, 0.5][i]
    amp = [0.9, 1.0, 1.0, 0.85, 0.95, 0.85, 0.95, 0.85, 0.95, 0.85, 1.35, 0.45][i]
    rot = 0.16 * i
    L0 = cv.L.copy()
    sweep = 360 * min(1.0, appear)
    R1, R2, RIN = 172, 160, 106
    for R, w, a in ((R1, 3.0, 1.0), (R2, 1.6, 0.7), (RIN, 2.2, 0.85), (52, 1.8, 0.8)):
        pts, _ = arc_pts(C, C, R, R, -90 + math.degrees(rot), -90 + math.degrees(rot) + sweep, 120)
        cv.stroke(pts, w * 3, a * 0.18)
        cv.stroke(pts, w, a)
    # chấm rune giữa 2 vòng ngoài
    for k in range(24):
        ang = rot + TAU * k / 24
        if (k / 24) * 360 > sweep:
            continue
        cv.blob(C + 166 * math.cos(ang), C + 166 * math.sin(ang), 1.4, 0.9)
    cv.disk(C, C, R1, 0.12, soft=3)
    if i >= 1:
        ta = [0, 0.35, 0.8, 1, 1, 1, 1, 1, 1, 1, 1, 1][i]
        for k, g in enumerate(TRIGRAMS):
            ang = rot + TAU * k / 8
            ca, sa = math.cos(ang), math.sin(ang)
            tn = (-sa, ca)
            for line in range(3):
                rr = 120 + line * 14
                px, py = C + rr * ca, C + rr * sa
                half = 18 + line * 2
                solid = (g >> line) & 1
                segs = [(-half, half)] if solid else [(-half, -4), (4, half)]
                for s0, s1 in segs:
                    p0 = (px + tn[0] * s0, py + tn[1] * s0)
                    p1 = (px + tn[0] * s1, py + tn[1] * s1)
                    cv.stroke([p0, p1], 6.5, 0.18 * ta)
                    cv.stroke([p0, p1], 2.4, 1.15 * ta)
            # nan hoa giữa các quẻ
            a2 = ang + TAU / 16
            cv.stroke([(C + RIN * math.cos(a2), C + RIN * math.sin(a2)), (C + R2 * math.cos(a2), C + R2 * math.sin(a2))], 1.0, 0.35 * ta)
        # tâm trận: ô "井" (lưới 3×3) xoay ngược + lõi sáng trơn — không dùng thái cực đồ
        g = 40 * min(1, appear)
        cr, sr = math.cos(-rot * 1.6), math.sin(-rot * 1.6)

        def rp(u, v):
            return (C + u * cr - v * sr, C + u * sr + v * cr)
        for o in (-g / 3, g / 3):
            for p0, p1 in ((rp(-g * 0.95, o), rp(g * 0.95, o)), (rp(o, -g * 0.95), rp(o, g * 0.95))):
                cv.stroke([p0, p1], 6.0, 0.16 * ta)
                cv.stroke([p0, p1], 2.2, 1.0 * ta)
        for k in range(4):
            a3 = -rot * 1.6 + TAU * k / 4 + TAU / 8
            cv.blob(C + 36 * math.cos(a3), C + 36 * math.sin(a3), 2.2, 0.9 * ta)
        cv.blob(C, C, 9, 1.0 * ta)
    cv.blob(C, C, 70, 0.12)
    add = cv.L - L0
    cv.L = L0 + add * amp


# ---------------------------------------------------------------- 11. fx_arrow (64×16, proj)
def draw_arrow(cv, x_tail, x_tip, y, scale=1.0, a=1.0, glow=True):
    L = x_tip - x_tail
    hx = x_tip - 9 * scale
    if glow:
        cv.stroke([(x_tail, y), (x_tip, y)], 2.6 * scale, 0.22 * a)
    cv.stroke([(x_tail + 2 * scale, y), (hx + 1, y)], 0.75 * scale, 0.7 * a)
    cv.poly([(x_tip, y), (hx, y - 3.2 * scale), (hx + 2 * scale, y), (hx, y + 3.2 * scale)], 1.25 * a, blur=0.25)
    for s in (-1, 1):
        cv.poly([(x_tail, y), (x_tail + 7 * scale, y), (x_tail + 4 * scale, y + s * 3.0 * scale), (x_tail - 1.5 * scale, y + s * 3.0 * scale)], 0.55 * a, blur=0.3)
    _ = L


def fx_arrow(i, cv):
    draw_arrow(cv, 6, 60, 8, 1.0, 1.0)


# ---------------------------------------------------------------- 12. fx_lien_tien (192, proj, lặp 4)
def fx_lien_tien(i, cv):
    ph = TAU * i / 4
    for k, (dx, dy) in enumerate(((0, 0), (-26, -13), (-26, 13))):
        tip = 150 + dx
        y = 96 + dy
        sh = 0.85 + 0.15 * math.cos(ph + k * 2.1)
        cv.stroke([(tip - 40, y), (tip - 100, y)], [2.4, 0.6], [0.55 * sh, 0.0])
        cv.stroke([(tip - 40, y), (tip - 86, y)], [0.8, 0.3], [0.9 * sh, 0.0])
        for j in range(3):
            u = (j / 3 + i / 4) % 1
            x = tip - 44 - u * 52
            cv.blob(x, y + 3.5 * math.sin(TAU * (u + k * 0.3)), 1.4, 0.8 * (1 - u))
        draw_arrow(cv, tip - 44, tip, y, 1.5, 1.05 * sh)
        cv.blob(tip - 6, y, 6, 0.3 * sh)


# ---------------------------------------------------------------- 13. fx_tien_vu (256, ground)
def fx_tien_vu(i, cv):
    C = 128
    rng = np.random.default_rng(131)
    land = []
    while len(land) < 18:
        x, y = rng.uniform(-1, 1), rng.uniform(-1, 1)
        if x * x + y * y <= 1:
            land.append((C + x * 106, C + y * 62, rng.integers(1, 6), rng.uniform(-0.15, 0.15)))
    cv.disk(C, C, 106, [0.06, 0.08, 0.1, 0.11, 0.11, 0.1, 0.07, 0.03][i], soft=8, ry_scale=0.6)
    cv.ring(C, C, 108, 1.8, [0.35, 0.45, 0.45, 0.4, 0.35, 0.28, 0.16, 0.06][i], ry_scale=0.6)
    dvec = np.array([-0.32, -1.0])
    dvec /= np.linalg.norm(dvec)
    for lx, ly, d, tilt in land:
        t = i - d
        fall = min(42.0, (ly - 10) / 2.4)
        if t < -2:
            continue
        if t < 0:
            tipx, tipy = lx + dvec[0] * fall * (-t), ly + dvec[1] * fall * (-t)
            tail = (tipx + dvec[0] * 24, tipy + dvec[1] * 24)
            cv.stroke([tail, (tipx, tipy)], [0.5, 2.2], [0.1, 0.55])
            cv.stroke([(tipx + dvec[0] * 12, tipy + dvec[1] * 12), (tipx, tipy)], [0.4, 0.9], [0.4, 1.25])
            cv.stroke([(tipx + dvec[0] * 30, tipy + dvec[1] * 30), tail], [0.3, 0.6], [0.0, 0.25])
        else:
            fade = max(0.0, 1 - t / 4.5) if i < 7 else max(0.0, 0.35 - 0.15 * t)
            if t <= 1:
                cv.blob(lx, ly, 7 - 2 * t, 1.3 - 0.6 * t, ry=3.5)
                cv.ring(lx, ly, 6 + 6 * t, 1.2, 0.8 - 0.4 * t, ry_scale=0.45)
            sx, sy = dvec[0] + tilt, dvec[1]
            cv.stroke([(lx, ly - 1), (lx + sx * 14, ly + sy * 14)], 0.75, 0.75 * fade)
            cv.blob(lx + sx * 14, ly + sy * 14, 1.8, 0.55 * fade)


# ---------------------------------------------------------------- 14. fx_ung_nhan (192, body, lặp 8)
EAGLE = [(-0.5, 0.5), (-0.46, 0.12), (-0.36, -0.2), (-0.16, -0.4), (0.1, -0.46), (0.3, -0.39), (0.45, -0.26),
         (0.56, -0.12), (0.63, 0.0), (0.61, 0.14), (0.53, 0.07), (0.45, 0.03), (0.34, 0.09), (0.2, 0.13),
         (0.1, 0.22), (-0.04, 0.36), (-0.1, 0.52), (-0.2, 0.38), (-0.29, 0.56), (-0.38, 0.42)]


def fx_ung_nhan(i, cv):
    ph = TAU * i / 8
    pulse = 0.85 + 0.15 * math.cos(ph)
    cx, cy, S = 96, 25, 42
    pts = [(cx + u * S, cy + v * S) for u, v in EAGLE]
    m = cv.mask_poly([pts], blur=0.4)
    edge = np.clip(m - ndimage.gaussian_filter(m, 1.6 * cv.ss), 0, None)
    cv.L += pulse * (0.1 * m + 1.7 * edge)
    cv.L += pulse * 0.22 * cv.mask_poly([pts], blur=4)
    ex, ey = cx + 0.24 * S, cy - 0.2 * S
    cv.blob(ex, ey, 2.0, 1.4 * pulse)
    cv.stroke([(cx + 0.04 * S, cy - 0.29 * S), (cx + 0.36 * S, cy - 0.27 * S)], 0.8, 0.8 * pulse)
    # vòng gió dưới chân
    cv.ring(96, 144, 44 + 3 * math.sin(ph), 2.2, 0.55 * pulse, ry_scale=0.32)
    # 3 dải gió xoắn đi lên (tuần hoàn theo pha)
    for j in range(3):
        for seg in range(2):
            u0 = ((j / 3 + seg / 2 + i / 8) % 1)
            ys = np.linspace(0, 0.22, 12) + u0
            ok = ys < 1
            ys = ys[ok]
            if len(ys) < 2:
                continue
            th = ph * 0 + TAU * (ys * 1.2 + j / 3)
            x = 96 + 46 * np.cos(th) * (1 - 0.25 * ys)
            y = 146 - ys * 110
            front = 0.45 + 0.55 * (np.sin(th) + 1) / 2
            env = np.sin(np.pi * ys) * front
            cv.stroke(np.c_[x, y], 0.6 + 1.6 * env, 0.95 * env)


# ---------------------------------------------------------------- 15. fx_xuyen_van (192, proj, lặp 6)
def fx_xuyen_van(i, cv):
    ph = TAU * i / 6
    y = 96
    tip = 176
    for j in range(7):
        u = (j / 7 + i / 6) % 1
        x = 128 - u * 112
        r = 6 + u * 13
        yy = y + 9 * math.sin(TAU * u * 1.3 + j * 1.7)
        a = 0.65 * (1 - u) ** 1.2 * min(1, u * 6 + 0.2)
        cv.blob(x, yy, r, a, ry=r * 0.75)
        cv.blob(x - r * 0.4, yy - r * 0.35, r * 0.6, a * 0.6)
    for j in range(3):
        u = (j / 3 + i / 6) % 1
        x = 140 - u * 90
        a = 0.85 * (1 - u)
        cv.ring(x, y, 5 + 4 * u, 1.2, a, ry_scale=3.6)
    cv.stroke([(tip - 20, y), (8, y)], [5.5, 1.0], [0.5, 0.0])
    cv.stroke([(tip - 16, y), (tip - 120, y)], [9, 2], [0.25 + 0.04 * math.cos(ph), 0.0])
    draw_arrow(cv, tip - 104, tip, y, 2.6, 1.1)
    cv.stroke([(tip - 96, y), (tip - 26, y)], 1.0, 1.25)
    cv.blob(tip - 12, y, 12, 0.45 + 0.08 * math.cos(ph))


# ---------------------------------------------------------------- 16. fx_hit (96, body)
def fx_hit(i, cv):
    C = 48
    rng = np.random.default_rng(161)
    rays = [(k * TAU / 8 + rng.uniform(-0.18, 0.18), rng.uniform(0.75, 1.15)) for k in range(8)]
    core = [1.6, 1.9, 0.6, 0.15][i]
    cv.blob(C, C, [7, 11, 8, 6][i], core)
    r0 = [3, 5, 16, 28][i]
    r1 = [16, 32, 38, 41][i]
    aa = [1.0, 1.5, 0.85, 0.35][i]
    ww = [2.0, 3.2, 1.6, 0.9][i]
    for ang, l in rays:
        p0 = (C + r0 * math.cos(ang), C + r0 * math.sin(ang))
        p1 = (C + r1 * l * math.cos(ang), C + r1 * l * math.sin(ang))
        cv.stroke([p0, p1], [ww, 0.4], [aa, aa * 0.3])
    if i >= 1:
        cv.ring(C, C, [0, 14, 24, 32][i], 1.8, [0, 0.9, 0.5, 0.18][i])


# ---------------------------------------------------------------- 17. fx_levelup (192, body; chân y=144)
def fx_levelup(i, cv):
    fy = 144
    ring_r = [22, 40, 54, 63, 68, 71, 73, 74, 0, 0, 0, 0][i]
    if ring_r:
        cv.ring(96, fy, ring_r, 2.6, [1.4, 1.2, 0.9, 0.7, 0.5, 0.35, 0.22, 0.1, 0, 0, 0, 0][i], ry_scale=0.3)
    cv.blob(96, fy, 26, [1.0, 0.8, 0.6, 0.5, 0.45, 0.45, 0.45, 0.4, 0.3, 0.2, 0.1, 0.04][i], ry=8)
    top = [fy, fy - 70, fy - 140, fy - 140, fy - 140, fy - 140, fy - 140, fy - 140, fy - 140, fy - 140, fy - 140, fy - 140][i]
    cw = [0, 9, 12, 11, 10, 10.5, 10, 10.5, 9, 7, 4.5, 2.5][i]
    ca = [0, 0.95, 1.2, 0.9, 0.82, 0.86, 0.82, 0.86, 0.68, 0.45, 0.26, 0.11][i]
    if cw:
        ys = np.linspace(fy, top, 16)
        s = np.linspace(0, 1, 16)
        prof = (1 - s) ** 0.5 * np.clip(s * 8, 0, 1) + 0.15
        cv.stroke(np.c_[np.full(16, 96), ys], cw * 2.2 * (0.7 + 0.3 * prof), ca * 0.22 * prof)
        cv.stroke(np.c_[np.full(16, 96), ys], cw * (0.6 + 0.4 * prof), ca * 0.5 * prof)
        cv.stroke(np.c_[np.full(16, 96), ys], cw * 0.3 * (0.6 + 0.4 * prof), ca * 0.9 * prof)
    rng = np.random.default_rng(171)
    for k in range(18):
        x = 96 + rng.uniform(-36, 36)
        sp = rng.uniform(9, 15)
        t = i - rng.uniform(0.5, 5)
        if t < 0:
            continue
        y = fy - 8 - sp * t
        if y < 10:
            continue
        a = 1.3 * min(1, t + 0.3) * (1 if i < 9 else (12 - i) / 3)
        cv.blob(x, y, 1.6, a)
        cv.stroke([(x, y), (x, y + 7)], 0.7, a * 0.4)
    # chữ 升
    if i >= 3:
        k = i - 3
        sc = [1.35, 1.12, 1.0, 1.0, 1.0, 1.0, 1.0, 0.98, 0.96][k]
        al = [0.8, 1.0, 1.0, 1.0, 1.0, 1.0, 0.75, 0.45, 0.18][k]
        yc = 24 - max(0, k - 5) * 2
        m = cv.text_mask("升", FONT_CJK, 34 * sc, 96, yc, blur=0.3)
        g = cv.text_mask("升", FONT_CJK, 34 * sc, 96, yc, blur=3.0)
        cv.L += al * (1.35 * m + 0.55 * g)


# ---------------------------------------------------------------- 18. fx_boss_slam (384, ground; bắt đầu ở lúc chạm đất)
def fx_boss_slam(i, cv):
    C = 192
    nz = cv.noise(6, 1801)
    cracks = crack_set(181, C, C, 12, 18, 16, 9, ry=1.0)
    flash = [1.8, 0.9, 0.45, 0.25, 0.12, 0.06, 0.02, 0][i]
    cv.blob(C, C, 34, flash)
    L0 = cv.L.copy()
    # vành bụi lan ra
    r = 30 + 150 * ease_out(min(1, (i + 0.6) / 6))
    w = 22 - 1.8 * i
    a = [0.9, 1.05, 0.95, 0.8, 0.6, 0.42, 0.25, 0.1][i]
    cv.ring(C, C, r, w, a)
    cv.ring(C, C, r - w * 0.6, w * 1.2, a * 0.35)
    cv.ring(C, C, r + w * 0.3, w * 0.25, a * 0.8)
    cv.disk(C, C, r * 0.95, [0.22, 0.18, 0.14, 0.11, 0.08, 0.05, 0.03, 0.01][i], soft=12)
    rng = np.random.default_rng(182)
    for k in range(18):
        ang = rng.uniform(0, TAU)
        rr = r * rng.uniform(0.7, 1.0)
        cv.blob(C + rr * math.cos(ang), C + rr * math.sin(ang), w * rng.uniform(0.6, 1.0), a * 0.3)
    add = cv.L - L0
    cv.L = L0 + add * (0.45 + 0.9 * nz)
    grow = min(1.0, (i + 1) / 3)
    fade = [1, 1, 1, 0.9, 0.7, 0.5, 0.3, 0.12][i]
    draw_cracks(cv, cracks, grow, 1.35 * fade, 0.4 * fade, 2.2, 6.5)
    # đá vụn văng
    for k in range(22):
        ang = rng.uniform(0, TAU)
        sp = rng.uniform(14, 24)
        t = i + 0.5
        rr = 24 + sp * t
        lift = max(0.0, 14 * t - 2.6 * t * t)
        if rr > 172:
            continue
        cv.blob(C + rr * math.cos(ang), C + rr * math.sin(ang) - lift, 2.4, max(0, 1.2 - 0.15 * i))


# name: (fn, cell_w, cell_h, frames, element, anchor, loop, extra)
EFFECTS = {
    "fx_slash": (fx_slash, 192, 192, 5, "phys", "body", False, {}),
    "fx_hoanh_tao": (fx_hoanh_tao, 256, 256, 8, "phys", "ground", False, {}),
    "fx_dot_kich": (fx_dot_kich, 192, 192, 6, "phys", "body", False, {}),
    "fx_thiet_bich": (fx_thiet_bich, 192, 192, 8, "buff", "body", True, {}),
    "fx_ba_vuong": (fx_ba_vuong, 384, 384, 10, "fire", "ground", False, {}),
    "fx_phu_chu": (fx_phu_chu, 64, 64, 4, "buff", "proj", True, {"edge": 3}),
    "fx_hoa_ke": (fx_hoa_ke, 256, 256, 10, "fire", "ground", False, {}),
    "fx_loi_kich": (fx_loi_kich, 128, 256, 6, "lightning", "ground", False, {"top": 10}),
    "fx_hoi_xuan": (fx_hoi_xuan, 192, 192, 8, "heal", "body", False, {}),
    "fx_bat_tran": (fx_bat_tran, 384, 384, 12, "array", "ground", False, {}),
    "fx_arrow": (fx_arrow, 64, 16, 1, "wind", "proj", True, {"edge": 1.5}),
    "fx_lien_tien": (fx_lien_tien, 192, 192, 4, "wind", "proj", True, {}),
    "fx_tien_vu": (fx_tien_vu, 256, 256, 8, "wind", "ground", False, {}),
    "fx_ung_nhan": (fx_ung_nhan, 192, 192, 8, "wind", "body", True, {}),
    "fx_xuyen_van": (fx_xuyen_van, 192, 192, 6, "wind", "proj", True, {}),
    "fx_hit": (fx_hit, 96, 96, 4, "phys", "body", False, {}),
    "fx_levelup": (fx_levelup, 192, 192, 12, "buff", "body", False, {}),
    "fx_boss_slam": (fx_boss_slam, 384, 384, 8, "earth", "ground", False, {}),
}
