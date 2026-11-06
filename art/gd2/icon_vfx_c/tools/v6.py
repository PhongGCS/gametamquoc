"""
art/gd2/icon_vfx_c/tools/v6.py — vùng 6 Kinh Châu / Xích Bích (0 credit, vẽ bằng script).

  cd server-hero-tam-quoc && uv run -q --python 3.12 --with pillow --with numpy --with scipy \
      python art/gd2/icon_vfx_c/tools/v6.py

- fx_mon_thuy_long_cot 192 ×12 (không lặp, 12 fps), tâm ô = chân điểm đích: phép nước vùng giao long.
    0–2 xoáy nước trên mặt đất/nước (báo trước), 3 bùng, 4–7 cột nước phun lên + vương miện bọt,
    8–9 cột sụp, giọt rơi, 10–11 vòng sóng loang + bọt tan.
    Ramp "nuoc" = lõi trắng bọt #FFFFFF · chính sóng #8FD0E6 · viền Nước #4FA3C7; viền tối 1 px Xanh đậm #1F4E5F.
- fx_mon_hoa_thuyen_no 192 ×12 (không lặp), tâm ô = thân hỏa thuyền: tự nổ — lóe, cầu lửa to bốc lên, vòng chấn
    trên nước, 12 cục dầu cháy bắn vòng cung rơi xuống rồi cháy tiếp trên mặt nước. Ramp Lửa §6, viền tối #2A1A12.
- icon_mui_ten_tao 64: bó 6 mũi tên quân Tào (cán gỗ, đầu thép, lông đen), buộc thừng, thẻ giấy chữ 曹.
Ra: sprites/*, preview_icon_vfx_v6.png, *.gif, checks_v6.json; thêm mục vào sprites_entries.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fx_v4 import ART, NV, OUT, TAU, Canvas, downsample, ease_out, flame, render  # noqa: E402
import vfx_lib  # noqa: E402  (fx_v4 đã thêm đường dẫn)
from icons_v4 import FONT_CJK, MI, OL, P, S, add_outer_outline, canvas, crop, hx  # noqa: E402
from process_sprite import palette_from_style_guide  # noqa: E402

ROOT = ART.parent
vfx_lib.ELEMENTS["nuoc"] = ("FFFFFF", "8FD0E6", "4FA3C7")
RIM_WATER = (0x1F, 0x4E, 0x5F)
RIM_FIRE = (0x2A, 0x1A, 0x12)


def dark_rim(img, w, n, col, thr=175, rim_a=215):
    out = img.copy()
    for f in range(n):
        c = out[:, f * w:(f + 1) * w]
        solid = c[..., 3] >= thr
        lab, k = ndimage.label(solid)
        if k:
            sz = ndimage.sum(solid, lab, range(1, k + 1))
            solid = np.isin(lab, [j + 1 for j, v in enumerate(sz) if v >= 8])
        rim = ndimage.binary_dilation(solid, structure=np.ones((3, 3), bool)) & ~solid
        put = rim & (c[..., 3] < rim_a)
        c[put, :3] = col
        c[put, 3] = rim_a
    return out


def streak_noise(cv, seed, sx=1.4, sy=10.0):
    rng = np.random.default_rng(seed)
    n = ndimage.gaussian_filter(rng.standard_normal((cv.H, cv.W)), (sy * cv.ss, sx * cv.ss), mode="wrap")
    return (n - n.min()) / (n.max() - n.min() + 1e-9)


# ============================================================ cột nước giao long
def fx_thuy(i, cv):
    C = 96
    G = C
    rng = np.random.default_rng(606)
    # --- xoáy nước (0–9): 3 tay xoáy elip quay, mờ dần khi cột lên
    sw = [0.9, 1.1, 1.3, 1.0, 0.7, 0.55, 0.45, 0.35, 0.25, 0.12, 0, 0][i]
    if sw:
        R = [26, 36, 44, 46, 46, 46, 46, 46, 46, 46, 0, 0][i]
        rot = 0.9 * i
        for arm in range(3):
            pts, ws, al = [], [], []
            for k in range(22):
                t = k / 21
                ang = rot + TAU * arm / 3 + t * 2.6
                r = R * (0.18 + 0.82 * t)
                pts.append((C + r * math.cos(ang), G + r * 0.5 * math.sin(ang)))
                ws.append(1.0 + 1.8 * t)
                al.append(sw * (0.5 + 0.7 * math.sin(math.pi * t)))
            cv.stroke(pts, ws, al)
        cv.ring(C, G, R, 1.6, sw * 0.8, ry_scale=0.5)
        cv.disk(C, G, R * 0.9, sw * 0.18, soft=4, ry_scale=0.5)
        cv.blob(C, G, 5, sw * 0.9, ry=3)
    # --- cột nước (3–9)
    hh = [0, 0, 0, 34, 70, 84, 88, 84, 62, 34, 0, 0][i]
    ww = [0, 0, 0, 9, 13, 15, 15, 14, 12, 9, 0, 0][i]
    ca = [0, 0, 0, 1.1, 1.3, 1.25, 1.2, 1.1, 0.8, 0.5, 0, 0][i]
    if hh:
        sn = streak_noise(cv, 900 + i)
        W = cv.win(C - 3 * ww - 10, G - hh - 12, C + 3 * ww + 10, G + 8)
        X, Y = cv.X[W], cv.Y[W]
        v = (G - Y) / hh
        vc = np.clip(v, 0, 1)
        hw = ww * (0.75 + 0.55 * vc ** 1.5)
        sx = 2.5 * np.sin(vc * 4 + i * 0.8) * vc
        top = np.where(v > 1, np.exp(-((v - 1) / 0.08) ** 2), 1.0)
        bot = np.where(v < 0, np.exp(-(v / 0.06) ** 2), 1.0)
        prof = np.exp(-((X - C - sx) / hw) ** 4)
        cv.L[W] += ca * prof * top * bot * (0.45 + 0.9 * sn[W])
        # mũ bọt trên đỉnh
        for k in range(7):
            a0 = -math.pi / 2 + (k - 3) * 0.45
            rr = ww * (1.0 + 0.4 * rng.uniform())
            x = C + rr * math.cos(a0) * 1.4
            y = G - hh + rr * math.sin(a0) * 0.6 + 4
            cv.blob(x, y, 3.2 + rng.uniform(0, 2), 0.9 * ca)
        # vương miện bọt ở chân
        for k in range(9):
            a0 = math.pi + math.pi * k / 8
            L = ww * 1.8 + 10 * min(1, (i - 2) / 3)
            x0, y0 = C + ww * 0.9 * math.cos(a0), G + 2
            x1 = C + (ww + L) * math.cos(a0)
            y1 = G - 6 - 10 * abs(math.sin(a0)) * min(1, (i - 2) / 2) + 2
            cv.stroke([(x0, y0), ((x0 + x1) / 2, y1 - 6), (x1, y1 + 4)], [2.4, 1.6, 0.8], [ca * 0.9, ca * 0.8, ca * 0.3])
    # --- giọt nước bắn (4–11): parabol
    if i >= 4:
        for k in range(18):
            a0 = rng.uniform(0, TAU)
            sp = rng.uniform(18, 34)
            vz = rng.uniform(40, 80)
            z0 = rng.uniform(30, 80)
            t = (i - 4) / 6
            x = C + sp * t * math.cos(a0) * 1.6
            yg = G + sp * t * 0.5 * math.sin(a0) * 1.6
            z = z0 + vz * t - 110 * t * t
            if z > -2:
                y = yg - max(z, 0)
                cv.stroke([(x, y), (x, y - 4)], [1.6, 0.8], [1.0, 0.3])
            elif t < 1.4:
                cv.ring(x, yg, 3 + 4 * (-z / 60), 0.8, 0.5, ry_scale=0.5)
    # --- vòng sóng loang (8–11)
    if i >= 8:
        t = (i - 8) / 3
        for rr, aa in ((30 + 34 * ease_out(t), 1.3), (18 + 26 * ease_out(t), 0.9)):
            cv.ring(C, G, rr, 2.6 - 1.2 * t, aa * (1 - 0.75 * t), ry_scale=0.5)
        for k in range(10):
            a0 = TAU * k / 10 + 0.3
            r0 = 22 + 30 * ease_out(t) + rng.uniform(-4, 4)
            cv.blob(C + r0 * math.cos(a0), G + r0 * 0.5 * math.sin(a0), 2.2, 0.9 * (1 - 0.7 * t))


# ============================================================ hỏa thuyền tự nổ
def fx_hoa_thuyen(i, cv):
    C = 96
    G = 104  # mặt nước dưới thân thuyền (tâm ô 96 = thân thuyền, lửa bốc cao hơn)
    rng = np.random.default_rng(611)
    nz = cv.noise(5, 6100 + i)
    if i == 0:
        cv.blob(C, C, 20, 2.2, ry=15)
        cv.blob(C, C, 34, 0.5, ry=26)
        cv.ring(C, G, 30, 3, 1.2, ry_scale=0.5)
        for j in range(10):
            t = TAU * j / 10
            cv.stroke([(C + 8 * math.cos(t), C + 6 * math.sin(t)), (C + 54 * math.cos(t), C + 40 * math.sin(t))],
                      [3, 0.6], [1.6, 0.1])
    L0 = cv.L.copy()
    # cầu lửa: phồng 1–3, bốc lên + mỏng 4–8
    fb_r = [0, 30, 42, 50, 50, 46, 40, 32, 22, 12, 0, 0][i]
    fb_a = [0, 2.0, 1.8, 1.5, 1.25, 1.0, 0.8, 0.6, 0.45, 0.3, 0, 0][i]
    rise = [0, 0, 2, 6, 12, 18, 24, 30, 36, 42, 0, 0][i]
    if fb_r:
        cy = C - rise
        fa = fb_a * 0.42
        rr = np.random.default_rng(77)
        for j in range(16):  # cầu lửa = chùm bướu lửa (cam làm chủ, lõi chỉ ở giữa)
            t = rr.uniform(0, TAU)
            d0 = fb_r * 0.62 * math.sqrt(rr.uniform())
            cv.blob(C + d0 * math.cos(t + i * 0.15), cy + d0 * 0.8 * math.sin(t + i * 0.15),
                    fb_r * rr.uniform(0.22, 0.34), fa * rr.uniform(0.5, 0.8))
        cv.blob(C, cy - fb_r * 0.1, fb_r * 0.26, fa * 1.4)
        if i >= 3:  # thân nấm nối xuống mặt nước
            cv.stroke([(C, G), (C, cy + fb_r * 0.4)], [12, 7], [fa * 0.6, fa * 0.35])
        for j in range(5):  # lưỡi lửa liếm lên
            flame(cv, C + (j - 2) * fb_r * 0.32, cy - fb_r * 0.35, fb_r * 0.9, 6, fa * 0.9, i * 1.4 + j, 0.7)
    # vòng chấn trên nước 1–5
    if 1 <= i <= 5:
        t = (i - 1) / 4
        cv.ring(C, G, 34 + 50 * ease_out(t), 3.0 - 1.6 * t, 0.7 * (1 - t) + 0.05, ry_scale=0.5)
    # dầu cháy bắn: 12 cục, bay vòng cung, rơi xuống cháy tiếp
    if i >= 1:
        for k in range(12):
            a0 = TAU * k / 12 + rng.uniform(-0.2, 0.2)
            sp = rng.uniform(46, 76)
            vz = rng.uniform(70, 110)
            T = 2 * vz / 200  # thời gian bay (đơn vị: 1 = 6 frame)
            t = (i - 1) / 6
            gx = C + sp * t * math.cos(a0) if t < T else C + sp * T * math.cos(a0)
            gy = G + sp * t * 0.5 * math.sin(a0) if t < T else G + sp * T * 0.5 * math.sin(a0)
            gx = max(14, min(178, gx))
            gy = max(24, min(178, gy))
            if t < T:
                z = vz * t - 100 * t * t
                y = gy - z
                # đuôi lửa: hướng ngược vận tốc
                dt = 0.05
                z2 = vz * (t - dt) - 100 * (t - dt) ** 2
                xb = C + sp * (t - dt) * math.cos(a0)
                yb = G + sp * (t - dt) * 0.5 * math.sin(a0) - z2
                cv.stroke([(xb, yb), (gx, y)], [1.0, 3.0], [0.3, 1.6])
                cv.blob(gx, y, 3.6, 1.1)
            else:
                age = (t - T) * 6
                a = max(0.0, 1.3 - 0.16 * age)
                if a > 0:
                    cv.disk(gx, gy, 5, a * 0.4, soft=1.5, ry_scale=0.5)
                    flame(cv, gx, gy, 14 + 6 * math.sin(age + k), 4.2, a * 0.9, age * 1.7 + k, 0.7)
    # than đỏ bay (6–11)
    if i >= 6:
        for k in range(14):
            a0 = rng.uniform(0, TAU)
            r0 = rng.uniform(0, 40)
            tt = i - 5
            x = C + r0 * math.cos(a0) + 3 * math.sin(tt + k)
            y = C - 10 + r0 * 0.5 * math.sin(a0) - tt * rng.uniform(5, 9)
            if y > 8:
                cv.blob(x, y, 1.6, max(0, 1.3 - 0.15 * tt))
    add = cv.L - L0
    cv.L = (L0 + add * (0.55 + 0.75 * nz)) * 0.7


def build_fx(fn, el, rim, n=12, cw=192, gain=1.8):
    Ls = []
    for i in range(n):
        cv = Canvas(cw, cw, 2)
        fn(i, cv)
        cv.edge_fade(6.0)
        Ls.append(cv.L)
    return dark_rim(render([downsample(l) for l in Ls], el, gain=gain), cw, n, rim), render(Ls, el, gain=gain)


# ============================================================ icon bó mũi tên quân Tào
WOOD, WOOD_L, WOOD_D = hx("A0703A"), hx("D4A537"), hx("8A5A34")
STEEL, STEEL_D, STEEL_L = hx("9AA3AD"), hx("5E6670"), hx("DCE3EA")
FEATH, FEATH_L = hx("2B2321"), hx("6E6A62")
ROPE, ROPE_D = hx("B9A27E"), hx("7A5230")
PAPER, INK = hx("EAD9B5"), hx("2A1A12")


def arrow(d, tail, head, w=4.6):
    tx, ty = tail
    hx_, hy = head
    vx, vy = hx_ - tx, hy - ty
    L = math.hypot(vx, vy)
    ux, uy = vx / L, vy / L
    nx, ny = -uy, ux

    def at(s, o=0.0):
        return (tx + ux * s + nx * o, ty + uy * s + ny * o)
    # cán
    d.polygon(P([at(0, -w / 2), at(L - 15, -w / 2), at(L - 15, w / 2), at(0, w / 2)]), fill=WOOD, outline=OL, width=int(1.2 * S))
    d.line(P([at(2, -w / 4), at(L - 14, -w / 4)]), fill=WOOD_L, width=int(0.9 * S))
    # đầu thép (mũi tam giác + ngạnh)
    tip = [at(L - 17, -6.4), at(L, 0), at(L - 17, 6.4), at(L - 13, 0)]
    d.polygon(P(tip), fill=STEEL, outline=OL, width=int(1.4 * S))
    d.polygon(P([at(L - 16, -5.2), at(L - 1, 0), at(L - 13, 0)]), fill=STEEL_L)
    d.line(P([at(L - 11, 0), at(L - 2, 0)]), fill=STEEL_D, width=int(0.8 * S))
    # lông đen (2 cánh), lệch về đuôi
    for s in (-1, 1):
        vane = [at(3, s * w / 2), at(5, s * 9.5), at(24, s * 8.5), at(28, s * w / 2)]
        d.polygon(P(vane), fill=FEATH, outline=OL, width=int(1.2 * S))
        for k in range(3):  # thớ lông
            d.line(P([at(8 + k * 5, s * w / 2), at(6 + k * 5, s * 5.6)]), fill=FEATH_L, width=int(0.8 * S))
    # khấc đuôi
    d.line(P([at(-1.5, 0), at(1, 0)]), fill=WOOD_D, width=int(3 * S))


def mui_ten_tao():
    im, d = canvas()
    tie = (58, 70)
    ang0 = math.radians(-48)
    spreads = [-10, 6, -3, 10, -6, 2]  # độ xòe (độ)
    order = [0, 3, 1, 4, 2, 5]
    for idx in order:
        a = ang0 + math.radians(spreads[idx])
        off = (idx - 2.5) * 3.0
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        cx, cy = tie[0] + nx * off, tie[1] + ny * off
        tail = (cx - ux * 54, cy - uy * 54)
        head = (cx + ux * 56, cy + uy * 56)
        arrow(d, tail, head)
    # thừng buộc ngang bó (2 vòng)
    a = ang0
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    for s in (-4, 4):
        bx, by = tie[0] + ux * s, tie[1] + uy * s
        p0 = (bx - nx * 14, by - ny * 14)
        p1 = (bx + nx * 14, by + ny * 14)
        d.line(P([p0, p1]), fill=OL, width=int(5.2 * S))
        d.line(P([p0, p1]), fill=ROPE, width=int(3.2 * S))
        for k in range(-2, 3):
            q = (bx + nx * k * 4.2, by + ny * k * 4.2)
            d.line(P([(q[0] - ux * 1.4, q[1] - uy * 1.4), (q[0] + ux * 1.4 + nx * 1.2, q[1] + uy * 1.4 + ny * 1.2)]),
                   fill=ROPE_D, width=int(0.9 * S))
    # nút + dây thả xuống tới thẻ
    knot = (tie[0] + nx * 15, tie[1] + ny * 15)
    d.ellipse(P([(knot[0] - 3.4, knot[1] - 3.4), (knot[0] + 3.4, knot[1] + 3.4)]), fill=ROPE, outline=OL, width=int(1.4 * S))
    tag_c = (knot[0] + 9, knot[1] + 21)
    d.line(P([knot, (knot[0] + 3, knot[1] + 8), (tag_c[0], tag_c[1] - 9)]), fill=OL, width=int(3.2 * S), joint="curve")
    d.line(P([knot, (knot[0] + 3, knot[1] + 8), (tag_c[0], tag_c[1] - 9)]), fill=ROPE, width=int(1.6 * S), joint="curve")
    tw, th = 11, 13
    d.rectangle(P([(tag_c[0] - tw, tag_c[1] - th), (tag_c[0] + tw, tag_c[1] + th)]), fill=PAPER, outline=OL, width=int(2 * S))
    font = ImageFont.truetype(FONT_CJK, int(22 * S))
    d.text((tag_c[0] * S, (tag_c[1] + 1) * S), "曹", font=font, fill=INK, anchor="mm")
    return crop(im)


ICONS = {"icon_mui_ten_tao": mui_ten_tao}
FX = {
    "fx_mon_thuy_long_cot": (fx_thuy, "nuoc", RIM_WATER, 1.8),
    "fx_mon_hoa_thuyen_no": (fx_hoa_thuyen, "fire", RIM_FIRE, 4.0),
}


def blend(bg, fr, mode):
    al = fr[..., 3:] / 255
    if mode == "ADD":
        return np.clip(bg + fr[..., :3] * al, 0, 255)
    return bg * (1 - al) + fr[..., :3] * al


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for nm, (fn, el, rim, gn) in FX.items():
        one, two = build_fx(fn, el, rim, gain=gn)
        Image.fromarray(one, "RGBA").save(OUT / f"{nm}.png", optimize=True)
        Image.fromarray(two, "RGBA").save(OUT / f"{nm}@2x.png", optimize=True)
    for nm, fn in ICONS.items():
        c2, c1 = MI.finish(add_outer_outline(MI.place(fn(), 128, 112), 2), 64)
        Image.fromarray(c2, "RGBA").save(OUT / f"{nm}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT / f"{nm}.png")

    # ---- kiểm §10 + tím
    pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
    res = {}
    for nm, (cw, n) in {**{k: (192, 12) for k in FX}, **{k: (64, 1) for k in ICONS}}.items():
        a = np.asarray(Image.open(OUT / f"{nm}.png").convert("RGBA")).astype(int)
        m = a[..., 3] > 0
        edge = max(int(max(c[0].max(), c[-1].max(), c[:, 0].max(), c[:, -1].max()))
                   for c in (a[:, f * cw:(f + 1) * cw, 3] for f in range(n)))
        px = a[m][:, :3]
        r = dict(size=[a.shape[1], a.shape[0]], expect=[cw * n, cw],
                 off_palette=int(sum(1 for p in map(tuple, px) if p not in pal)), edge_alpha_max=edge,
                 purple_5A2E8F=int(((px[:, 0] == 0x5A) & (px[:, 1] == 0x2E) & (px[:, 2] == 0x8F)).sum()))
        if n == 1:
            r["pieces"] = int(ndimage.label(a[..., 3] > 40)[1])
        res[nm] = r
        print(nm, r)
    (NV / "checks_v6.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))

    # ---- ảnh duyệt
    grass = Image.open(ROOT / "art/map/sprites/terrain_grass.png").convert("RGB")
    water = Image.open(ROOT / "art/map/sprites/terrain_water.png").convert("RGB")

    def tile(src, w, h):
        b = Image.new("RGB", (w, h))
        for yy in range(0, h, src.height):
            for xx in range(0, w, src.width):
                b.paste(src, (xx, yy))
        return b

    rows = []
    for nm, bgsrc in (("fx_mon_thuy_long_cot", water), ("fx_mon_hoa_thuyen_no", water)):
        fx = np.asarray(Image.open(OUT / f"{nm}.png")).astype(float)
        for mode in ("ADD", "MIX"):
            st = Image.new("RGB", (12 * 196, 192), (30, 22, 18))
            bg = np.asarray(tile(bgsrc, 192, 192), float)
            for f in range(12):
                o = blend(bg, fx[:, f * 192:(f + 1) * 192], mode)
                st.paste(Image.fromarray(o.astype(np.uint8)), (f * 196, 0))
            rows.append((f"{nm} 192x192 x12 @12fps [{mode}] (nen nuoc)", st))
    ic = Image.new("RGB", (300, 170), (0x1E, 0x16, 0x12))
    d = ImageDraw.Draw(ic)
    x = 8
    for nm in ICONS:
        im = Image.open(OUT / f"{nm}.png").convert("RGBA")
        for s in (1, 2):
            box = 76 * s
            d.rectangle((x, 8, x + box - 1, 8 + box - 1), fill=(0x2A, 0x1A, 0x12))
            d.rectangle((x + 2, 10, x + box - 3, 8 + box - 3), fill=(0x5A, 0x3A, 0x22))
            d.rectangle((x + 3, 11, x + box - 4, 8 + box - 4), outline=(0xE8, 0xE4, 0xD8), width=2)
            t = im.resize((64 * s, 64 * s), Image.NEAREST)
            ic.paste(t, (x + 6 * s, 8 + 6 * s), t)
            x += box + 10
    rows.append(("icon_mui_ten_tao 1x + 2x (o tui do)", ic))
    W = max(r.width for _, r in rows) + 16
    sheet = Image.new("RGB", (W, sum(r.height + 26 for _, r in rows) + 8), (30, 22, 18))
    dr = ImageDraw.Draw(sheet)
    y = 8
    for lbl, r in rows:
        dr.text((8, y), lbl, fill=(234, 217, 181))
        sheet.paste(r, (8, y + 18))
        y += r.height + 26
    sheet.save(NV / "preview_icon_vfx_v6.png")

    # gif: cột nước dưới chân hero; hỏa thuyền nổ trên nước (MIX)
    hero = Image.open(ROOT / "art/buoc2/sprites/hero_chien_nam_down.png").convert("RGBA").crop((0, 0, 128, 128))
    for nm, bgsrc, mode in (("fx_mon_thuy_long_cot", grass, "ADD"), ("fx_mon_hoa_thuyen_no", water, "MIX")):
        fx = np.asarray(Image.open(OUT / f"{nm}.png")).astype(float)
        frames = []
        for k in range(24):
            f = min(k, 11) if k < 18 else 11
            base = tile(bgsrc, 240, 300).convert("RGBA")
            if nm == "fx_mon_thuy_long_cot":
                base.alpha_composite(hero, (56, 190 - 120))
            b = np.asarray(base.convert("RGB"), float)
            if k < 12:
                x0, y0 = 120 - 96, 190 - 96  # tâm ô = chân điểm đích (y=190)
                b[y0:y0 + 192, x0:x0 + 192] = blend(b[y0:y0 + 192, x0:x0 + 192], fx[:, f * 192:(f + 1) * 192], mode)
            frames.append(Image.fromarray(b.astype(np.uint8)))
        frames[0].save(NV / f"{nm}.gif", save_all=True, append_images=frames[1:], duration=83, loop=0)

    ent_p = NV / "sprites_entries.json"
    ent = json.loads(ent_p.read_text()) if ent_p.exists() else {}
    for nm in FX:
        ent[nm] = {"cell": [192, 192], "pivot": [96, 96], "frames": 12, "fps": 12}
    for nm in ICONS:
        ent[nm] = {"cell": [64, 64], "pivot": [32, 32]}
    ent_p.write_text(json.dumps(ent, indent=1, ensure_ascii=False))
    print("ok")


if __name__ == "__main__":
    main()
