"""
art/vfx2/muu/tools/build.py — dựng 5 VFX Băng Long (nhánh muu).

  uv run -q --python 3.12 --with pillow --with numpy --with scipy python art/vfx2/muu/tools/build.py [tên ...]

Ảnh gốc (Meshy, source/): dragon.png (rồng băng ngang), crystals2.png (tinh thể băng rơi), spikes.png (gai băng trồi).
"""
import json
import math
import sys

import numpy as np
from PIL import Image

from lib import (BR, ICE_RGB, HEAL_RGB, Canvas, Dragon, Path2, extract, finish, load, resize, scene, smooth, trim)

OUT = BR / "sprites"
PRE = BR / "preview"

# ------------------------------------------------------------------ tài nguyên
DR_ADD = trim(load("dragon.png", (60, 70, 1310, 690)))
DR_NOR = trim(load("dragon.png", (60, 70, 1310, 690), normal=True))
SP_ADD = trim(load("spikes.png", (90, 150, 940, 930)))
SP_NOR = trim(load("spikes.png", (90, 150, 940, 930), normal=True))


def crystal(normal):
    """tinh thể rơi: xoay để mũi chỉ +x; trả (ảnh có vệt, ảnh chỉ thân, toạ độ mũi trong ảnh)."""
    p = trim(load("crystals2.png", (185, 15, 490, 340), normal=normal))
    a = p[..., 3]
    ys, xs = np.nonzero(a > 0.3)
    w = a[ys, xs]
    mx, my = (xs * w).sum() / w.sum(), (ys * w).sum() / w.sum()
    cov = np.cov(np.vstack([xs - mx, ys - my]), aweights=w)
    ev, evec = np.linalg.eigh(cov)
    d = evec[:, -1]
    if d[0] < 0:
        d = -d                                   # mũi ở phía phải-dưới
    ang = math.atan2(d[1], d[0])
    big = np.zeros((int(p.shape[0] * 1.6), int(p.shape[1] * 1.6), 4))
    cv = Canvas(big.shape[1], big.shape[0], ss=1)
    cv.paste(p, big.shape[1] / 2, big.shape[0] / 2, ang=-ang)
    r = trim(cv.p, 0.02)
    # thân = nửa phía mũi (bỏ vệt)
    h, w_ = r.shape[:2]
    xx = np.arange(w_)[None, :]
    alpha_cols = r[..., 3].max(0)
    body_start = int(np.argmax(r[..., 3].sum(0) > r[..., 3].sum(0).max() * 0.55)) - 6
    body = r * smooth((xx - body_start) / 8.0)[..., None]
    return r, trim(body, 0.02), (w_, h)


CR_ADD, CRB_ADD, _ = crystal(False)
CR_NOR, CRB_NOR, _ = crystal(True)


def ring(cv, cx, cy, r, ratio, width, alpha, color=None, layer=None):
    color = ICE_RGB[7] if color is None else np.asarray(color)
    s = cv.ss
    tgt = cv.p if layer is None else layer
    H, W = tgt.shape[:2]
    ry = r * ratio
    x0, x1 = int(max(0, (cx - r - width * 2) * s)), int(min(W, (cx + r + width * 2) * s + 1))
    y0, y1 = int(max(0, (cy - ry - width * 2) * s)), int(min(H, (cy + ry + width * 2) * s + 1))
    if x0 >= x1 or y0 >= y1 or alpha <= 0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    dx, dy = (xx + .5) / s - cx, ((yy + .5) / s - cy) / ratio
    d = np.hypot(dx, dy) - r
    a = np.exp(-(d / width) ** 2 * 2) * alpha
    lay = np.zeros(a.shape + (4,))
    lay[..., :3] = color * a[..., None]
    lay[..., 3] = a
    reg = tgt[y0:y1, x0:x1]
    tgt[y0:y1, x0:x1] = lay + reg * (1 - a[..., None])


def burst(cv, rng, cx, cy, k, n, power, life_k=1.0, size=(6, 14), up=0.6, grav=0.25, alpha=1.0, seed_ang=None):
    """mảnh băng văng: k = số frame kể từ lúc vỡ (0..). Toả về mọi phía, hơi thiên lên trên."""
    if k < 0:
        return
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi) if seed_ang is None else seed_ang + rng.uniform(-0.8, 0.8)
        sp = rng.uniform(0.5, 1.0) * power
        L = rng.uniform(*size)
        rot0 = rng.uniform(0, math.pi)
        spin = rng.uniform(-0.6, 0.6)
        t = k
        x = cx + math.cos(a) * sp * t
        y = cy + math.sin(a) * sp * t * 0.6 - up * sp * t + grav * 9 * t * t
        al = alpha * (1 - smooth((k - 1.5 * life_k) / (2.5 * life_k)))
        if al > 0.02:
            cv.shard(x, y, L, max(2.2, L * 0.38), rot0 + spin * t, al, light=rng.uniform(0.6, 0.95))


def mist(cv, rng, cx, cy, k, n, rad, alpha, spread=1.0):
    if k < 0:
        return
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.2, 1.0) * rad * spread * (0.5 + 0.5 * smooth(k / 3))
        r = rad * rng.uniform(0.35, 0.6) * (0.7 + 0.15 * k)
        al = alpha * (1 - smooth(k / 5.0)) * smooth((k + 1) / 1.5)
        cv.blob(cx + math.cos(a) * d, cy + math.sin(a) * d * 0.5, r, ICE_RGB[7], al, ry=r * 0.6)


def dragon_layer(cv, dragon, path, head_s, cut=None, glow=0.55, width=1.0, wave_amp=0.0, mul=None, alpha=1.0, cut_lo=None):
    lay = np.zeros_like(cv.p)

    def wave(s, u):
        return wave_amp * np.sin(s / 55.0 * 2 * math.pi) * smooth((dragon.length - u - 10) / 50.0)
    dragon.render(cv, path, head_s, cut=cut, width=width, wave=wave if wave_amp else None, layer=lay, alpha=alpha, cut_lo=cut_lo)
    if mul is not None:
        lay *= mul[..., None]
    sub = Canvas(cv.w, cv.h, cv.ss)
    sub.p = lay
    sub.glow(5, glow)
    cv.over(sub.p)


# ================================================================== m_2 fx_loi_kich — Băng Long Xuất Hải
def fx_loi_kich():
    cw, ch, n = 384, 512, 12
    cx, cy = cw / 2, ch / 2
    dragon = Dragon(DR_ADD, 300)
    path = Path2([(-260, 135), (-60, 105), (110, 100), (232, 140), (240, 205), (cx, cy)])
    L = path.L
    frames = []
    for f in range(n):
        cv = Canvas(cw, ch)
        rng = np.random.default_rng(7)
        imp = f - 5                              # frame va chạm = 5
        # dấu ngắm dưới đất (anticipation)
        if f < 6:
            k = (f + 1) / 6
            ring(cv, cx, cy, 34 - 10 * k, 0.45, 2.5, 0.25 + 0.45 * k, ICE_RGB[6])
            cv.blob(cx, cy, 18, ICE_RGB[6], 0.25 * k, ry=8)
        # rồng
        if f <= 9:
            hs = 360 + (L - 360) * (f / 5) ** 1.15 if f <= 5 else L + (f - 5) * 80
            dragon_layer(cv, dragon, path, hs, cut=L - 4, wave_amp=3, width=1.1, cut_lo=285,
                         alpha=smooth((f + 1) / 2.2))
            # khí lạnh nơi rồng hiện ra
            if f <= 5:
                mist(cv, np.random.default_rng(5), 34, 110, f, 5, 34, 0.35)
        # va chạm
        if imp >= 0:
            # sóng xung kích
            ring(cv, cx, cy, 30 + 30 * imp, 0.42, 5 + imp, 0.85 * (1 - smooth(imp / 5.5)), ICE_RGB[8])
            ring(cv, cx, cy, 14 + 18 * imp, 0.42, 3, 0.6 * (1 - smooth(imp / 4)), ICE_RGB[9])
            mist(cv, np.random.default_rng(3), cx, cy - 6, imp, 7, 60, 0.35)
            # gai băng trồi
            g = smooth((imp + 1) / 2.5)
            fade = 1 - smooth((imp - 3) / 3)
            if fade > 0:
                cv.paste(SP_ADD, cx, cy + 22, sx=200 / SP_ADD.shape[1], sy=200 / SP_ADD.shape[1] * (0.25 + 0.75 * g),
                         pivot=(SP_ADD.shape[1] / 2, SP_ADD.shape[0] * 0.9), alpha=0.95 * fade)
            # mảnh vỡ + tia
            burst(cv, np.random.default_rng(11), cx, cy - 20, imp, 18, 22, size=(7, 16), alpha=0.95)
            burst(cv, np.random.default_rng(12), cx, cy - 30, imp - 3, 14, 18, size=(6, 13), alpha=0.9)
            if imp <= 2:
                cv.blob(cx, cy - 18, 46 - 8 * imp, ICE_RGB[9], 0.9 - 0.3 * imp)
                cv.star(cx, cy - 22, 70 - 10 * imp, 0.9 - 0.3 * imp)
            for i in range(10):
                r2 = np.random.default_rng(40 + i)
                if r2.uniform() < 0.7:
                    cv.star(cx + r2.uniform(-90, 90), cy - r2.uniform(0, 110) - imp * 6, r2.uniform(5, 10),
                            (1 - smooth((imp - r2.uniform(0, 3)) / 3)) * 0.9)
        frames.append(cv.p)
    return frames, cw, ch, 16, "add", "foot", False


# ================================================================== m_1 fx_hoa_ke — Tam Long Băng Phá
def fx_hoa_ke():
    cw, ch, n = 448, 448, 14
    cx, cy = cw / 2, ch / 2
    dr = Dragon(DR_NOR, 200)
    drf = Dragon(DR_NOR, 200, flip=True)
    hits = [(cx - 56, cy + 10), (cx + 2, cy - 16), (cx + 58, cy + 12)]
    # rồng hiện ra từ khí lạnh trên không rồi bổ xuống điểm đích
    paths = [
        (dr, Path2([(30, 60), (110, 52), (160, 110), hits[0]]), 0, (40, 62)),
        (dr, Path2([(140, 20), (205, 22), (240, 95), hits[1]]), 1, (150, 26)),
        (drf, Path2([(418, 66), (338, 54), (290, 112), hits[2]]), 2, (410, 68)),
    ]
    frames = []
    for f in range(n):
        cv = Canvas(cw, ch)
        # vùng băng trên đất (bán kính 110)
        zk = smooth(f / 3) * (1 - smooth((f - 11) / 2.5))
        if zk > 0:
            cv.blob(cx, cy, 112, ICE_RGB[7], 0.2 * zk, hard=0.75)
            ring(cv, cx, cy, 110, 1.0, 3, 0.6 * zk, ICE_RGB[7])
            ring(cv, cx, cy, 104, 1.0, 1.5, 0.45 * zk, ICE_RGB[9])
            rr = np.random.default_rng(5)
            for i in range(26):
                a = i / 26 * 2 * math.pi + rr.uniform(-0.08, 0.08)
                L = rr.uniform(8, 16) * smooth((f - 1 - i % 3) / 2)
                if L > 1:
                    cv.shard(cx + math.cos(a) * 110, cy + math.sin(a) * 110 - L * 0.3, L, L * 0.35,
                             -math.pi / 2 + rr.uniform(-0.5, 0.5), 0.9 * zk, light=0.85)
        # khí lạnh nơi rồng hiện
        for d, path, delay, (mx, my) in paths:
            mist(cv, np.random.default_rng(60 + delay), mx, my, f - delay + 1, 5, 30, 0.4)
        # rồng
        for d, path, delay, _ in paths:
            k = f - delay
            L = path.L
            if 0 <= k <= 8:
                hs = 70 + (L - 70) * (k / 5) ** 1.15 if k <= 5 else L + (k - 5) * 70
                dragon_layer(cv, d, path, hs, cut=L - 3, wave_amp=3, glow=0.4, cut_lo=-10,
                             alpha=smooth((k + 1) / 2))
        # gai băng lớn giữa (sau rồng thứ 3)
        imp = f - 7
        if imp >= 0:
            g = smooth((imp + 1) / 2.2)
            fade = 1 - smooth((imp - 3) / 3)
            if fade > 0:
                w = 230
                cv.paste(SP_NOR, cx, cy + 34, sx=w / SP_NOR.shape[1], sy=w / SP_NOR.shape[1] * (0.15 + 0.85 * g),
                         pivot=(SP_NOR.shape[1] / 2, SP_NOR.shape[0] * 0.9), alpha=fade)
            ring(cv, cx, cy, 40 + 26 * imp, 1.0, 5, 0.7 * (1 - smooth(imp / 4)), ICE_RGB[9])
            burst(cv, np.random.default_rng(77), cx, cy - 30, imp - 2, 22, 24, size=(8, 18))
            mist(cv, np.random.default_rng(78), cx, cy, imp, 8, 80, 0.3)
        # va chạm từng rồng
        for i, (hx, hy) in enumerate(hits):
            imp = f - paths[i][2] - 5
            if imp < 0:
                continue
            g = smooth((imp + 1) / 2)
            fade = 1 - smooth((imp - 3) / 3)
            if fade > 0:
                w = 140
                cv.paste(SP_NOR, hx, hy + 16, sx=w / SP_NOR.shape[1], sy=w / SP_NOR.shape[1] * (0.2 + 0.8 * g),
                         pivot=(SP_NOR.shape[1] / 2, SP_NOR.shape[0] * 0.9), alpha=fade)
            if imp <= 1:
                cv.blob(hx, hy - 10, 34 - 10 * imp, ICE_RGB[9], 0.85 - 0.4 * imp)
                cv.star(hx, hy - 16, 52, 0.9 - 0.45 * imp)
            burst(cv, np.random.default_rng(20 + i), hx, hy - 16, imp, 16, 20, size=(7, 16))
            mist(cv, np.random.default_rng(50 + i), hx, hy - 4, imp, 5, 44, 0.3)
        frames.append(cv.p)
    return frames, cw, ch, 16, "normal", "foot", False


# ================================================================== m_3 fx_hoi_xuan — Băng Long Hộ Thể
def fx_hoi_xuan():
    cw, ch, n = 256, 256, 12
    cx, cy = cw / 2, 124.0
    R = 70.0
    dragon = Dragon(DR_ADD, 140)
    # quỹ đạo: vòng nghiêng quanh cầu, 1,5 vòng (đi ngược chiều kim đồng hồ khi nhìn từ trên)
    pts = []
    for t in np.linspace(0, 2.2 * 2 * math.pi, 90):
        rr = 92 - 6 * t / (4.4 * math.pi)
        pts.append((cx + rr * math.cos(t + math.pi), 140 + rr * 0.62 * math.sin(t + math.pi) - 18 * math.sin(t * 0.5)))
    path = Path2(pts, n=900)
    H2, W2 = ch * 2, cw * 2
    Yg = (np.arange(H2)[:, None] + 0.5) / 2 * np.ones((1, W2))
    depth = 0.35 + 0.65 * smooth((Yg - 118) / 40)       # phía sau cầu mờ hơn
    yy, xx = np.mgrid[0:H2, 0:W2].astype(float)
    frames = []
    for f in range(n):
        cv = Canvas(cw, ch)
        grow = smooth((f + 0.5) / 3)
        out = smooth((f - 8.5) / 2.5)                     # vỡ cuối
        r = R * (0.55 + 0.45 * grow) * (1 + 0.08 * out)
        # cầu băng: viền sáng (fresnel) + lòng trong + vệt phản quang
        d = np.hypot((xx + .5) / 2 - cx, (yy + .5) / 2 - cy) / r
        rim = np.where(d <= 1, smooth((d - 0.62) / 0.38) ** 2 * 0.55 + 0.05, 0) + np.exp(-((d - 1) / 0.035) ** 2) * 0.55
        flick = 0.9 + 0.1 * math.sin(f * 1.7)
        a = rim * grow * (1 - out) * flick
        # gợn lục giác mờ trong cầu
        hexa = (np.abs(np.sin(((xx / 2 - cx) * 0.5 + (yy / 2 - cy) * 0.866) / 9)) < 0.08) | \
               (np.abs(np.sin(((xx / 2 - cx) * -0.5 + (yy / 2 - cy) * 0.866) / 9)) < 0.08) | \
               (np.abs(np.sin((xx / 2 - cx) / 9)) < 0.08)
        a = a + np.where((d < 1) & hexa, 0.08 * smooth((d - 0.3) / 0.6), 0) * grow * (1 - out)
        a = np.clip(a, 0, 1)
        lay = np.zeros_like(cv.p)
        lv = np.clip(0.55 + 0.45 * smooth((d - 0.8) / 0.2), 0, 1)
        col = np.stack([np.interp(lv, np.linspace(0, 1, len(ICE_RGB)), ICE_RGB[:, k]) for k in range(3)], -1)
        lay[..., :3] = col * a[..., None]
        lay[..., 3] = a
        cv.over(lay)
        if out < 1:
            cv.blob(cx - r * 0.42, cy - r * 0.5, r * 0.22, ICE_RGB[9], 0.45 * grow * (1 - out), ry=r * 0.12)
            cv.blob(cx + r * 0.35, cy + r * 0.55, r * 0.15, ICE_RGB[8], 0.25 * grow * (1 - out), ry=r * 0.07)
        # vòng gai băng dưới chân
        g = smooth((f - 0.5) / 2.5) * (1 - smooth((f - 9) / 2.5))
        if g > 0:
            ring(cv, cx, 176, r * 1.0, 0.32, 4, 0.55 * g, ICE_RGB[7])
            w = 150
            cv.paste(SP_ADD, cx, 182, sx=w / SP_ADD.shape[1], sy=w / SP_ADD.shape[1] * 0.42 * (0.3 + 0.7 * g),
                     pivot=(SP_ADD.shape[1] / 2, SP_ADD.shape[0] * 0.9), alpha=0.75 * g)
        # bông tuyết
        rr = np.random.default_rng(9)
        for i in range(9):
            a0 = rr.uniform(0, 2 * math.pi)
            dist = rr.uniform(80, 112)
            fx = cx + math.cos(a0) * dist
            fy = cy + math.sin(a0) * dist * 0.85 + f * rr.uniform(1.5, 3)
            tw = smooth((f - rr.uniform(0, 3)) / 2) * (1 - smooth((f - 9 - rr.uniform(0, 1.5)) / 2))
            if tw > 0:
                cv.flake(fx, fy, rr.uniform(5, 8.5), f * 0.15 + a0, 0.85 * tw)
        # rồng băng nhỏ lượn quanh
        if f <= 10:
            hs = 150 + f * 52
            dragon_layer(cv, dragon, path, hs, width=0.75, glow=0.5, mul=depth, alpha=1 - smooth((f - 8) / 2.5))
        # mảnh cầu vỡ
        if f >= 9:
            k = f - 8.5
            rr2 = np.random.default_rng(13)
            for i in range(22):
                a0 = rr2.uniform(0, 2 * math.pi)
                sp = rr2.uniform(8, 14)
                x = cx + math.cos(a0) * (r + sp * k)
                y = cy + math.sin(a0) * (r + sp * k) + 3 * k * k
                cv.shard(x, y, rr2.uniform(7, 12), 4, a0 + k * 0.5, 0.95 * (1 - smooth((k - 0.5) / 2.5)), light=0.9)
        # hạt hồi máu bay lên
        hr = np.random.default_rng(17)
        for i in range(10):
            t0 = hr.uniform(1, 6)
            k = f - t0
            if 0 <= k <= 5:
                x = cx + hr.uniform(-40, 40)
                y = 170 - k * hr.uniform(14, 20)
                al = smooth(k / 1) * (1 - smooth((k - 3) / 2))
                cv.star(x, y, hr.uniform(4, 6.5), 0.9 * al, color=HEAL_RGB[1] if i % 2 else HEAL_RGB[2])
        frames.append(cv.p)
    return frames, cw, ch, 14, "add", "body", False


# ================================================================== m_4 fx_bat_tran — Băng Tinh Vẫn Lạc
def fx_bat_tran():
    cw, ch, n = 560, 560, 14
    cx, cy = cw / 2, ch / 2
    rng = np.random.default_rng(4)
    N = 20
    crs = []
    for i in range(N):
        while True:
            rr = 180 * math.sqrt(rng.uniform(0.03, 1))
            a = rng.uniform(0, 2 * math.pi)
            px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
            if all(math.hypot(px - q[0], py - q[1]) > 48 for q in crs):
                break
        t = 1.6 + (i * 7.4 / N) + rng.uniform(-0.4, 0.4)
        crs.append((px, py, t, rng.uniform(0.75, 1.15), rng.uniform(-0.12, 0.12)))
    crs.sort(key=lambda c: c[1])
    th = math.radians(62)
    dvec = (math.cos(th), math.sin(th))
    D = 360
    TF = 2.0                              # số frame rơi
    frames = []
    for f in range(n):
        cv = Canvas(cw, ch)
        zk = smooth((f + 0.5) / 3) * (1 - smooth((f - 11) / 2.5))
        # vùng sương giá bán kính 200 (làm chậm)
        if zk > 0:
            cv.blob(cx, cy, 204, ICE_RGB[7], 0.16 * zk, hard=0.8)
            ring(cv, cx, cy, 200, 1.0, 3.5, 0.55 * zk, ICE_RGB[6])
            ring(cv, cx, cy, 193, 1.0, 1.5, 0.45 * zk, ICE_RGB[9])
            rr = np.random.default_rng(6)
            for i in range(40):
                a = i / 40 * 2 * math.pi + rr.uniform(-0.05, 0.05)
                L = rr.uniform(8, 18) * smooth((f - i % 4 * 0.5) / 2)
                if L > 1:
                    cv.shard(cx + math.cos(a) * 200, cy + math.sin(a) * 200 - L * 0.3, L, L * 0.35,
                             -math.pi / 2 + rr.uniform(-0.6, 0.6), 0.85 * zk, light=0.85)
            mr = np.random.default_rng(8)
            for i in range(14):
                a = mr.uniform(0, 2 * math.pi)
                d = mr.uniform(40, 170)
                cv.blob(cx + math.cos(a) * d + f * 1.5, cy + math.sin(a) * d, mr.uniform(30, 50), ICE_RGB[8],
                        0.10 * zk, ry=mr.uniform(12, 20))
        # vết đất + gai + tinh thể cắm
        for i, (px, py, t, sc, jit) in enumerate(crs):
            k = f - t
            if k < 0:
                continue
            fade = 1 - smooth((k - 3.5) / 2.5)
            if fade <= 0:
                continue
            ring(cv, px, py, 26 + 5 * min(k, 3), 0.45, 4, 0.55 * fade, ICE_RGB[3])
            g = smooth((k + 1) / 2)
            w = 115 * sc
            cv.paste(SP_NOR, px, py + 8, sx=w / SP_NOR.shape[1], sy=w / SP_NOR.shape[1] * (0.2 + 0.8 * g),
                     pivot=(SP_NOR.shape[1] / 2, SP_NOR.shape[0] * 0.9), alpha=0.95 * fade)
            # tinh thể cắm xiên xuống đất (chỉ thân, mũi chìm)
            if k < 3:
                Lb = CRB_NOR.shape[1]
                s_ = 92 * sc / Lb
                ang = th + jit
                cv.paste(CRB_NOR, px - math.cos(ang) * Lb * s_ * 0.25, py - math.sin(ang) * Lb * s_ * 0.25 - 4,
                         ang=ang, scale=s_, alpha=1 - smooth((k - 1.5) / 1.5))
        # mảnh vỡ + chớp
        for i, (px, py, t, sc, jit) in enumerate(crs):
            k = f - t
            if k < 0:
                continue
            if k <= 1:
                cv.blob(px, py - 8, 34 * sc, ICE_RGB[9], 0.85 - 0.45 * k)
                cv.star(px, py - 14, 56 * sc, 0.9 - 0.5 * k)
            burst(cv, np.random.default_rng(100 + i), px, py - 12, k, 12, 18 * sc, size=(6, 15))
            mist(cv, np.random.default_rng(200 + i), px, py, k, 4, 46 * sc, 0.3)
        # tinh thể đang rơi
        for i, (px, py, t, sc, jit) in enumerate(crs):
            p = (f - (t - TF)) / TF
            if p < 0 or p >= 1:
                continue
            ang = th + jit
            s_ = 210 * sc / CR_NOR.shape[1]
            tipx = px - dvec[0] * D * (1 - p)
            tipy = py - dvec[1] * D * (1 - p)
            Lw = CR_NOR.shape[1] * s_
            ccx, ccy = tipx - math.cos(ang) * Lw / 2, tipy - math.sin(ang) * Lw / 2
            cv.paste(CR_NOR, ccx, ccy, ang=ang, scale=s_, alpha=smooth(p * 3 + 0.2))
        frames.append(cv.p)
    return frames, cw, ch, 14, "normal", "foot", False


# ================================================================== m_basic fx_phu_chu — Băng Châm
def fx_phu_chu():
    cw, ch, n = 96, 48, 4
    cx, cy = cw / 2, ch / 2
    frames = []
    for f in range(n):
        cv = Canvas(cw, ch)
        ph = f / n * 2 * math.pi
        # vệt sáng phía sau
        for j in range(7):
            x = cx + 10 - j * 7
            cv.blob(x, cy + math.sin(ph + j * 0.9) * 1.2, 8 - j * 0.8, ICE_RGB[6 + (j < 2) * 2], 0.55 - j * 0.07, ry=3.5 - j * 0.3)
        rr = np.random.default_rng(3)
        for j in range(8):
            u = (rr.uniform(0, 1) + f / n) % 1
            x = cx + 6 - u * 46
            y = cy + rr.uniform(-9, 9) * u
            cv.star(x, y, 3.5 * (1 - u) + 1.5, 0.9 * (1 - u))
        s_ = 60 / CRB_ADD.shape[1]
        cv.blob(cx + 12, cy, 22, ICE_RGB[6], 0.35, ry=9)
        cv.paste(CRB_ADD, cx + 12, cy, scale=s_, alpha=1.0)
        cv.star(cx + 32, cy, 9 + 2 * math.sin(ph), 0.85)
        frames.append(cv.p)
    return frames, cw, ch, 12, "add", "proj", True


EFFECTS = {"fx_hoa_ke": fx_hoa_ke, "fx_loi_kich": fx_loi_kich, "fx_hoi_xuan": fx_hoi_xuan,
           "fx_bat_tran": fx_bat_tran, "fx_phu_chu": fx_phu_chu}


def preview(name, sheet, cw, ch, n, fps, mode, anchor, loop):
    frames = [sheet[:, i * cw:(i + 1) * cw] for i in range(n)]
    if anchor == "proj":
        w, h = cw + 220, max(160, ch + 120)
        hx, hy = 70, h // 2 + 60
        seq = []
        for i in range(12):
            base = scene(frames[0][:1, :1] * 0, "add", "foot", w, h, hx, hy)
            from lib import draw_fx
            draw_fx(base, frames[i % n], hx + 60 + i * 9, hy - 50, "add")
            seq.append(base)
    else:
        w, h = cw + 40, ch + 40
        hx, hy = w // 2, h // 2 + (48 if anchor == "body" else 0)
        seq = [scene(fr, mode, anchor, w, h, hx, hy) for fr in frames]
        seq += [scene(frames[0] * 0, mode, anchor, w, h, hx, hy)] * 4
    ims = [Image.fromarray(s.astype(np.uint8)) for s in seq]
    ims[0].save(PRE / f"{name}.gif", save_all=True, append_images=ims[1:], duration=int(1000 / fps), loop=0)
    return seq


def main():
    OUT.mkdir(exist_ok=True)
    PRE.mkdir(exist_ok=True)
    names = sys.argv[1:] or list(EFFECTS)
    ent_path = BR / "sprites_entries.json"
    entries = json.loads(ent_path.read_text()) if ent_path.exists() else {}
    checks = {}
    for name in names:
        frames, cw, ch, fps, mode, anchor, loop = EFFECTS[name]()
        n = len(frames)
        s1, s2 = finish(frames, cw, ch, heal=(name == "fx_hoi_xuan"))
        Image.fromarray(s1).save(OUT / f"{name}.png", optimize=True)
        Image.fromarray(s2).save(OUT / f"{name}@2x.png", optimize=True)
        entries[name] = {"cell": [cw, ch], "frames": n, "fps": fps}
        a = s1[..., 3].astype(float) / 255
        fa = [round(float(a[:, i * cw:(i + 1) * cw].mean()), 3) for i in range(n)]
        border = max(int(s1[0].max()), int(s1[-1].max()), *(int(s1[:, i * cw, 3].max()) for i in range(n)),
                     *(int(s1[:, (i + 1) * cw - 1, 3].max()) for i in range(n)))
        checks[name] = {"size": list(s1.shape[1::-1]), "cell": [cw, ch], "frames": n, "fps": fps, "blend": mode,
                        "dur_s": round(n / fps, 2), "frame_alpha_mean": fa, "border_alpha_max": border}
        print(name, checks[name])
        seq = preview(name, s1, cw, ch, n, fps, mode, anchor, loop)
        # frame đỉnh cho contact
        peak = {"fx_hoa_ke": 7, "fx_loi_kich": 5, "fx_hoi_xuan": 6, "fx_bat_tran": 7, "fx_phu_chu": 0}[name]
        Image.fromarray(seq[peak].astype(np.uint8)).save(PRE / f"{name}_peak.png")
    ent_path.write_text(json.dumps(entries, indent=1, ensure_ascii=False))
    cp = PRE / "checks.json"
    old = json.loads(cp.read_text()) if cp.exists() else {}
    old.update(checks)
    cp.write_text(json.dumps(old, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
