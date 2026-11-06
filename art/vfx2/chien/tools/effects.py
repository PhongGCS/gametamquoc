"""4 chiêu Hỏa Long. Mỗi hàm trả list frame RGBA thẳng (0..1) ở 2x."""
import numpy as np
from scipy import ndimage

from lib import (S, Dragon, add_light, ease_out, fbm, heat_layer, light_to_rgba, load_cut, over, place,
                 premult_to_rgba, ring_heat, splat, ss)

_D = None


def dragon():
    global _D
    if _D is None:
        _D = Dragon()
    return _D


def burst_src():
    """chớp nổ hình sao: lấy nửa trên ảnh impact rồi lật đối xứng (bỏ đĩa đất)."""
    b = load_cut("cut_burst.png")
    # bỏ hạt đá nâu (ADD làm thành vệt xám): giữ điểm có màu thật đủ sáng
    rgb = b[..., :3] / np.maximum(b[..., 3:4], 1e-3)
    keep = np.clip((rgb.max(-1) - 0.55) / 0.12, 0, 1)
    b = b * keep[..., None]
    cy = 321
    top = b[:cy]
    full = np.concatenate([top, top[::-1][:, ::-1]], 0)
    return full, (full.shape[1] / 2, cy)


# ====================================================================== c_2 Hỏa Long Xuất Hải (ADD, xoay)
def dot_kich():
    W, H, n = 640, 256, 10
    D = dragon()
    burst, banc = burst_src()
    cx, cy = W / 2 * S, H / 2 * S
    L = 290 * S
    k = L / D.w
    mx, my = D.mouth
    frames = []
    rng = np.random.default_rng(3)
    sparks = [(rng.uniform(-0.9, 0.9), rng.uniform(60, 190), rng.uniform(0.6, 1.2)) for _ in range(26)]
    embers = [(rng.uniform(0, 1), rng.uniform(-30, 30), rng.uniform(-14, -3), rng.uniform(0.5, 1)) for _ in range(40)]
    for i in range(n):
        light = np.zeros((H * S, W * S, 3))
        # vị trí miệng theo thời gian: lao vào (f0..f3), nhích thêm, rồi tan
        t_in = ease_out(i / 3)
        mouth_x = cx + (-260 * S) * (1 - t_in) + (10 * S) * ss((i - 3) / 6)
        head_x = mouth_x + (D.w - mx) * k
        head_y = cy + (D.spine - my) * k
        xs = np.linspace(head_x - L, head_x, 160)
        env = np.clip((head_x - xs) / (120 * S), 0, 1) ** 1.2
        ph = i * 0.9
        ys = head_y + 13 * S * np.sin((head_x - xs) / (85 * S) * 2 * np.pi * 0.5 * 1.0 + ph) * env
        dis = ss((i - 4) / 5.0)
        lay = D.render((H * S, W * S), np.stack([xs, ys], 1), dissolve=dis, alpha=1.0)
        # đuôi mờ khi còn ngoài ô
        light = add_light(light, lay)
        # vệt lửa sau lưng (nhiệt)
        Hf = np.zeros((H * S, W * S))
        for j, x in enumerate(xs[::8]):
            age = (head_x - x) / L
            yv = ys[::8][j]
            splat(Hf, x - 20 * S * age, yv + 4 * S, 18 * S * (0.6 + age), 9 * S * (0.6 + age), 0.35 * (1 - age) * (1 - dis * 0.8))
        # đốm lửa bay ra khi tan
        for (u, dy, vy, sz) in embers:
            if dis <= 0:
                continue
            x = head_x - L * (1 - u) * 0.95
            y = head_y + dy * S + vy * S * dis * 3
            a = max(0, 1 - abs(dis - u * 0.7) * 1.8) * (1 - dis * 0.5)
            splat(Hf, x, y, 2.5 * S * sz, 2.5 * S * sz, 1.4 * a)
        # chớp ngoạm + nổ phía trước
        if i >= 3:
            q = (i - 3) / (n - 4)
            # chớp tâm
            fl = max(0, 1 - q * 2.2)
            splat(Hf, cx + 6 * S, cy, 24 * S * (1 + q), 20 * S * (1 + q), 1.6 * fl)
            # tia lửa bắn về phía trước
            for (dy, dist, sp) in sparks:
                r0 = dist * S * ease_out(q * 1.4 * sp)
                x = cx + 10 * S + r0
                y = cy + dy * r0 * 0.55
                a = max(0, 1 - q * 1.15)
                splat(Hf, x, y, 9 * S, 2.2 * S, 1.1 * a, ang=np.arctan2(dy * 0.55, 1))
        light = add_light(light, heat_layer(Hf, 2.2))
        if i >= 3:
            q = (i - 3) / (n - 4)
            sc = (0.16 + 0.22 * ease_out(q * 1.5)) * S * 0.5
            a = 1.0 if q < 0.35 else max(0, 1 - (q - 0.35) / 0.65)
            b = place((H * S, W * S), burst, cx + 70 * S + 40 * S * q, cy, sc * 1.25, 0, banc, sy=sc, alpha=a)
            light = add_light(light, b * 0.9)
        # mờ dần mép trái (rồng chui ra từ ngoài ô)
        xx = np.arange(W * S)[None, :, None]
        light *= np.clip(xx / (70 * S), 0, 1) ** 1.3
        frames.append(light_to_rgba(light))
    return frames, (W, H), 16


# ====================================================================== c_1 Tam Long Phá Thiên (thường, chân)
def hoanh_tao():
    W = H = 384
    n = 12
    D = dragon()
    cx, cy = W / 2 * S, H / 2 * S
    L = 190 * S
    frames = []
    rng = np.random.default_rng(11)
    noise = fbm((H * S, W * S), 5, (8, 16, 32))
    embers = [(rng.uniform(0, 2 * np.pi), rng.uniform(40, 175), rng.uniform(0.2, 1), rng.uniform(0.6, 1.2)) for _ in range(70)]
    # quỹ đạo xoắn ốc (chung cho 3 rồng, lệch góc 120°)
    PH = np.linspace(0, 2.3 * np.pi, 900)
    R = (6 + 170 * (PH / PH[-1]) ** 0.85) * S
    for i in range(n):
        q = i / (n - 1)
        pm = np.zeros((H * S, W * S, 4))
        # --- mặt đất: vùng nóng + vòng lửa r=120
        Hf = np.zeros((H * S, W * S))
        rr = 120 * S * ease_out((i - 1) / 4) if i >= 1 else 0
        fade = 1 - ss((i - 8) / 3.5)
        if rr > 0:
            Hf += ring_heat(Hf.shape, cx, cy, rr, 5 * S, 1.05 * fade, noise=np.roll(noise, i * 9, 1), flick=0.45)
            Hf += ring_heat(Hf.shape, cx, cy, rr * 0.55, 18 * S, 0.22 * fade * (1 - q))
            # lưỡi lửa bốc lên trên vòng
            for a in np.linspace(0, 2 * np.pi, 34, endpoint=False):
                ph = (a * 3.7 + i * 0.8) % 1.0
                x = cx + np.cos(a) * rr
                y = cy + np.sin(a) * rr
                hgt = (6 + 10 * ((np.sin(a * 5 + i * 1.3) + 1) / 2)) * S
                splat(Hf, x, y - hgt * 0.6, 4 * S, hgt * 0.6, 0.55 * fade * (0.6 + 0.4 * ph))
        # lõi chớp ở chân lúc tung chiêu
        splat(Hf, cx, cy, 26 * S * (1 + q), 16 * S * (1 + q), 1.3 * max(0, 1 - i / 4))
        ground = heat_layer(Hf, 2.0, 0.95)
        pm = over(pm, ground)
        # --- 3 rồng xoắn ốc bung ra
        layers = []
        sh = (60 + 520 * ease_out(i / 9.5)) * S   # arc-length đầu rồng
        dis = ss((i - 7) / 4.5)
        for j in range(3):
            th0 = j * 2 * np.pi / 3 + 0.3
            px = cx + R * np.cos(PH + th0)
            py = cy + R * np.sin(PH + th0)
            P = np.stack([px, py], 1)
            seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            s0, s1 = sh - L, sh
            sel = (seg >= max(0, s0)) & (seg <= s1)
            if sel.sum() < 4:
                continue
            path = P[sel]
            # nếu chưa ra hết: kéo dài đuôi ngược về tâm (ẩn bằng cut_tail)
            if s0 < 0:
                t = P[1] - P[0]
                t /= np.linalg.norm(t)
                ext = P[0][None] - t[None] * np.linspace(-s0, 0, 20, endpoint=False)[:, None]
                path = np.concatenate([ext, path])
            lay = D.render((H * S, W * S), path, length=L, dissolve=dis, cut_tail=(-s0 if s0 < 0 else None))
            layers.append(lay)
        for lay in layers:
            pm = over(pm, lay)
        # --- tàn lửa
        Hf2 = np.zeros((H * S, W * S))
        for (a, r, ph, sz) in embers:
            tt = q * 1.4 - ph * 0.5
            if tt <= 0 or tt > 1:
                continue
            x = cx + np.cos(a + tt * 0.8) * r * S * (0.5 + tt * 0.6)
            y = cy + np.sin(a + tt * 0.8) * r * S * (0.5 + tt * 0.6) - tt * 26 * S
            splat(Hf2, x, y, 1.8 * S * sz, 1.8 * S * sz, 1.5 * (1 - tt))
        pm = over(pm, heat_layer(Hf2, 3.0))
        frames.append(premult_to_rgba(pm))
    return frames, (W, H), 16


# ====================================================================== c_3 Long Viêm Hộ Thể (ADD, thân, lặp)
def thiet_bich():
    W = H = 256
    n = 12
    D = dragon()
    cx, cy = W / 2 * S, H / 2 * S
    fy = cy + 48 * S             # chân
    rx, ry = 74 * S, 40 * S
    oc = (cx, cy + 2 * S)        # tâm quỹ đạo
    L = 150 * S
    frames = []
    rng = np.random.default_rng(21)
    embers = [(rng.uniform(-60, 60), rng.uniform(0, 1), rng.uniform(40, 110), rng.uniform(0.6, 1.2)) for _ in range(28)]
    tongues = [(a, rng.uniform(0, 1), rng.uniform(0.7, 1.3)) for a in np.linspace(0, 2 * np.pi, 22, endpoint=False)]
    for i in range(n):
        ph = i / n               # 0..1, chu kỳ lặp
        light = np.zeros((H * S, W * S, 3))
        # --- vòng lửa dưới chân (elip phối cảnh)
        Hf = np.zeros((H * S, W * S))
        Hf += ring_heat(Hf.shape, cx, fy, 46 * S, 3.2 * S, 0.95, ry_scale=0.36)
        Hf += ring_heat(Hf.shape, cx, fy, 30 * S, 2.0 * S, 0.45 + 0.1 * np.sin(2 * np.pi * ph), ry_scale=0.36)
        for (a, o, sc) in tongues:
            k = (ph * 2 + o) % 1.0          # mỗi lưỡi lửa bốc lên rồi tắt, 2 lần / chu kỳ
            x = cx + np.cos(a) * 46 * S
            y = fy + np.sin(a) * 46 * S * 0.36
            hgt = (8 + 16 * k) * S * sc
            back = np.sin(a) < 0
            splat(Hf, x, y - hgt * 0.5, 3.2 * S * (1 - 0.5 * k), hgt * 0.5, 0.55 * np.sin(np.pi * k) * (0.6 if back else 1))
        # tàn lửa bốc lên (tuần hoàn)
        for (x0, o, hmax, sz) in embers:
            k = (ph + o) % 1.0
            x = cx + x0 * S * 0.8 + 6 * S * np.sin(2 * np.pi * (k + o))
            y = fy - k * hmax * S
            splat(Hf, x, y, 1.4 * S * sz, 1.4 * S * sz, 1.3 * np.sin(np.pi * k))
        light = add_light(light, heat_layer(Hf, 2.2))
        # --- 2 rồng nhỏ lượn quanh (nửa vòng mỗi chu kỳ => lặp liền)
        for j in range(2):
            a0 = np.pi * ph + j * np.pi           # góc đầu rồng
            span = L / ((rx + ry) / 2)            # góc rồng chiếm
            ang = np.linspace(a0 - span, a0, 120)
            wob = 5 * S * np.sin(ang * 3 + 2 * np.pi * ph * 2)
            px = oc[0] + rx * np.cos(ang)
            py = oc[1] + ry * np.sin(ang) * 0.9 - 14 * S * np.cos(ang) * 0.0 + wob * 0.3 - 18 * S * np.sin(ang + 0.6) * 0.5
            lay = D.render((H * S, W * S), np.stack([px, py], 1), flip=False)
            # phía sau người (nửa trên elip) mờ hơn
            yy = np.arange(H * S)[:, None]
            depth = np.clip(0.55 + (yy - (oc[1] - ry * 0.4)) / (ry * 1.4) * 0.45, 0.5, 1.0)
            light = add_light(light, lay * depth[..., None] * 1.45)
        frames.append(light_to_rgba(light))
    return frames, (W, H), 12


# ====================================================================== c_4 Vẫn Thạch Hỏa Vũ (thường, chân)
def _crack(rng, n_branch=6, rmax=40):
    lines = []
    for b in range(n_branch):
        a = rng.uniform(0, 2 * np.pi)
        p = np.array([0.0, 0.0])
        pts = [p.copy()]
        ln = rng.uniform(0.5, 1.0) * rmax
        steps = 6
        for s in range(steps):
            a += rng.uniform(-0.6, 0.6)
            p = p + np.array([np.cos(a), np.sin(a) * 0.55]) * ln / steps
            pts.append(p.copy())
        lines.append(np.array(pts))
        if rng.random() < 0.6:
            k = rng.integers(2, 5)
            q = pts[k].copy()
            a2 = a + rng.choice([-1, 1]) * rng.uniform(0.6, 1.1)
            sub = [q.copy()]
            for s in range(3):
                q = q + np.array([np.cos(a2), np.sin(a2) * 0.55]) * ln / steps * 0.8
                sub.append(q.copy())
            lines.append(np.array(sub))
    return lines


def _rock_poly(rng, r):
    k = rng.integers(5, 8)
    ang = np.sort(rng.uniform(0, 2 * np.pi, k))
    rad = r * rng.uniform(0.65, 1.0, k)
    return np.stack([np.cos(ang) * rad, np.sin(ang) * rad], 1)


def ba_vuong():
    from PIL import Image, ImageDraw
    W = H = 576
    n = 14
    cx, cy = W / 2 * S, H / 2 * S
    met = load_cut("cut_meteor.png")
    burst, banc = burst_src()
    rng = np.random.default_rng(42)
    # 7 thiên thạch: (vị trí đất, frame chạm, cỡ)
    spots = [(0, 0, 6, 1.25)]
    for k in range(6):
        a = k * 2 * np.pi / 6 + rng.uniform(-0.3, 0.3)
        r = rng.uniform(95, 150)
        spots.append((np.cos(a) * r, np.sin(a) * r * 0.75, 3 + k % 3 + (k // 3) * 3 // 2, rng.uniform(0.8, 1.05)))
    spots.sort(key=lambda s: s[2])
    fall = np.array([0.5, 1.0])
    fall /= np.linalg.norm(fall)
    fall_ang = np.arctan2(fall[1], fall[0])
    src_ang = np.arctan2(1.0, 1.0)  # ảnh gốc rơi chéo 45°
    rock_anchor = (480, 495)
    cracks = [_crack(np.random.default_rng(100 + j), 7, 44 * sc) for j, (_, _, _, sc) in enumerate(spots)]
    debris = []
    for j, (x, y, fl, sc) in enumerate(spots):
        r2 = np.random.default_rng(200 + j)
        for d in range(7):
            a = r2.uniform(-np.pi, 0) if d < 5 else r2.uniform(0, np.pi)
            v = r2.uniform(40, 95) * sc
            debris.append((j, np.cos(a) * v, np.sin(a) * v * 0.6 - r2.uniform(30, 70), r2.uniform(3, 6.5) * sc, _rock_poly(r2, 1.0), r2.uniform(0, 6)))
    noise = fbm((H * S, W * S), 9, (8, 16, 32))
    frames = []
    for i in range(n):
        pm = np.zeros((H * S, W * S, 4))
        end_fade = 1 - ss((i - 10) / 3.6)
        # --- vòng báo 180 trên đất
        Hf = ring_heat((H * S, W * S), cx, cy, 180 * S, 3.5 * S, 0.75 * min(1, (i + 1) / 3) * end_fade,
                       noise=np.roll(noise, i * 11, 0), flick=0.5)
        # --- vết cháy + nứt (lớp đất)
        img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)
        for j, (x, y, fl, sc) in enumerate(spots):
            if i < fl:
                continue
            age = (i - fl) / (n - fl)
            gx, gy = cx + x * S, cy + y * S
            rx, ry = 40 * sc * S, 20 * sc * S
            dr.ellipse([gx - rx, gy - ry, gx + rx, gy + ry], fill=(36, 21, 14, int(150 * end_fade)))
            for ln in cracks[j]:
                pts = [(gx + p[0] * S, gy + p[1] * S) for p in ln]
                dr.line(pts, fill=(36, 21, 14, int(255 * end_fade)), width=int(5 * S))
            # khe nứt nóng (nhiệt), nguội dần
            hot = max(0.0, 1 - age * 1.3) * end_fade
            for ln in cracks[j]:
                for a_, b_ in zip(ln[:-1], ln[1:]):
                    for tt in np.linspace(0, 1, 4, endpoint=False):
                        p = a_ + (b_ - a_) * tt
                        splat(Hf, gx + p[0] * S, gy + p[1] * S, 1.1 * S, 1.1 * S, 0.55 * hot + 0.18 * end_fade)
            splat(Hf, gx, gy, 16 * sc * S, 8 * sc * S, 0.6 * hot)
        decal = np.asarray(img).astype(float) / 255
        decal[..., :3] *= decal[..., 3:4]
        pm = over(pm, decal)
        pm = over(pm, heat_layer(Hf, 2.4))
        # --- lửa bốc + chớp nổ + thiên thạch rơi
        Hf2 = np.zeros((H * S, W * S))
        top = np.zeros((H * S, W * S, 4))
        for j, (x, y, fl, sc) in enumerate(spots):
            gx, gy = cx + x * S, cy + y * S
            if i < fl:
                # đang rơi: 3 frame trước khi chạm
                p = 1 - (fl - i) / 3.2
                if p < 0:
                    continue
                d = (1 - p) * 260 * S
                mx_, my_ = gx - fall[0] * d, gy - fall[1] * d
                scale = 0.36 * sc
                lay = place((H * S, W * S), met, mx_, my_, scale, fall_ang - src_ang, rock_anchor, alpha=min(1, p * 2.5 + 0.3))
                top = over(top, lay)
                splat(Hf2, mx_, my_, 14 * sc * S, 14 * sc * S, 0.5)
            else:
                age = i - fl
                # chớp nổ (sprite) 0..3 frame
                if age <= 3:
                    q = age / 3
                    scb = (0.2 + 0.2 * ease_out(q * 1.6)) * sc
                    a = 1.0 if age < 2 else 0.5
                    top = over(top, place((H * S, W * S), burst, gx, gy - 14 * S * sc, scb, 0, banc, sy=scb * 0.9, alpha=a * end_fade))
                # cột lửa bốc
                if age <= 5:
                    q = age / 5
                    for t in range(5):
                        ox = (t - 2) * 7 * sc * S
                        hh = (20 + 26 * np.sin(np.pi * min(1, q * 1.3))) * sc * S * (1 - abs(t - 2) * 0.22)
                        splat(Hf2, gx + ox, gy - hh * 0.5, 5 * sc * S, hh * 0.55, 0.85 * (1 - q) ** 1.2 * end_fade)
        pm = over(pm, heat_layer(Hf2, 2.2))
        pm = over(pm, top)
        # --- đá vụn bắn ra (vật đặc)
        img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)
        for (j, vx, vy, r, poly, rot) in debris:
            x, y, fl, sc = spots[j]
            age = i - fl
            if age < 0 or age > 6:
                continue
            t = age / 6 * 0.75
            px = cx + (x + vx * t) * S
            py = cy + (y + vy * t + 140 * t * t) * S
            a = int(255 * min(1, (6 - age) / 2) * end_fade)
            c, s_ = np.cos(rot + age), np.sin(rot + age)
            pts = [(px + (p[0] * c - p[1] * s_) * r * S, py + (p[0] * s_ + p[1] * c) * r * S) for p in poly]
            dr.polygon(pts, fill=(94, 59, 38, a), outline=(36, 21, 14, a))
            hp = [(px + (p[0] * c - p[1] * s_) * r * S * 0.45 - r * 0.3 * S, py + (p[0] * s_ + p[1] * c) * r * S * 0.45 - r * 0.3 * S) for p in poly]
            dr.polygon(hp, fill=(156, 110, 72, a))
        deb = np.asarray(img).astype(float) / 255
        deb[..., :3] *= deb[..., 3:4]
        pm = over(pm, deb)
        frames.append(premult_to_rgba(pm))
    return frames, (W, H), 14


EFFECTS = {
    "fx_dot_kich": (dot_kich, "add", "body"),
    "fx_hoanh_tao": (hoanh_tao, "normal", "foot"),
    "fx_thiet_bich": (thiet_bich, "add", "body"),
    "fx_ba_vuong": (ba_vuong, "normal", "foot"),
}
