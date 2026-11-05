#!/usr/bin/env python3
"""Kiểm tra UI kit + dựng ảnh preview.

Chạy:  /opt/homebrew/bin/python3.14 art/ui/tools/check_ui.py
Ra:    art/ui/test_9slice.png, art/ui/preview_ui.png, art/ui/preview_ui_50pct.png + số liệu in ra stdout
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_ui as U  # noqa: E402

OUT = U.OUT
ROOT = U.ROOT
FONT_R = os.path.join(ROOT, "client/assets/fonts/BeVietnamPro-Regular.ttf")
FONT_B = os.path.join(ROOT, "client/assets/fonts/BeVietnamPro-Bold.ttf")


def L(n):
    return Image.open(os.path.join(OUT, n)).convert("RGBA")


def nine(img, w, h, m):
    l, t, r, b = m
    W, H = img.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    xs = [(0, l, 0, l), (l, W - r, l, w - r), (W - r, W, w - r, w)]
    ys = [(0, t, 0, t), (t, H - b, t, h - b), (H - b, H, h - b, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if sx1 <= sx0 or sy1 <= sy0 or dx1 <= dx0 or dy1 <= dy0:
                continue
            part = img.crop((sx0, sy0, sx1, sy1))
            if part.size != (dx1 - dx0, dy1 - dy0):
                part = part.resize((dx1 - dx0, dy1 - dy0), Image.BILINEAR)
            out.paste(part, (dx0, dy0))
    return out


def corner_check(src, dst, m):
    l, t, r, b = m
    W, H = src.size
    w, h = dst.size
    a, bb = np.asarray(src).astype(int), np.asarray(dst).astype(int)
    if t == 0 and b == 0:  # 3-slice ngang: so sánh nguyên 2 đầu
        t, b = H, 0
        diffs = [np.abs(a[:, :l] - bb[:, :l]).max(), np.abs(a[:, W - r:] - bb[:, w - r:]).max()]
        return max(diffs)
    diffs = [
        np.abs(a[:t, :l] - bb[:t, :l]).max(),
        np.abs(a[:t, W - r:] - bb[:t, w - r:]).max(),
        np.abs(a[H - b:, :l] - bb[h - b:, :l]).max(),
        np.abs(a[H - b:, W - r:] - bb[h - b:, w - r:]).max(),
    ]
    return max(diffs)


def edge_uniformity(img, m):
    """Độ lệch tối đa giữa các cột (cạnh trên/dưới) và các hàng (cạnh trái/phải) trong dải sẽ bị kéo giãn."""
    l, t, r, b = m
    a = np.asarray(img).astype(int)
    W, H = img.size
    mx = a[:, l:W - r]          # cột giữa: kéo giãn theo x
    dx = int(np.abs(mx - mx[:, :1]).max())
    if t == 0 and b == 0:
        return f"x={dx} y=n/a(3-slice)"
    my = a[t:H - b, :]          # hàng giữa: kéo giãn theo y
    dy = int(np.abs(my - my[:1, :]).max())
    return f"x={dx} y={dy}"


# ------------------------------------------------------------------ palette
def palette():
    base = [U.OUTLINE, U.WOOD, U.WOOD_L, U.PAPER, U.GOLD, U.PANEL, U.HP, U.MP, U.EXP, U.LOCKED,
            U.TITLE, U.GOLD_HI, U.BRONZE, U.BOW_WOOD, U.RED] + list(U.CLS.values())
    allc = []
    for c in base:
        allc += [c, U.shade(c), U.hi(c, 0.18), U.hi(c, 0.22), U.hi(c, 0.28), U.hi(c, 0.3), U.hi(c, 0.35),
                 U.hi(c, 0.4), U.hi(c, 0.5), U.hi(c, 0.12)]
    allc += [U.mix(U.WOOD, U.WOOD_L, 0.5), U.mix(U.WOOD_L, U.WOOD, 0.45), U.mix(U.PANEL, U.OUTLINE, 0.6),
             U.mix(U.PAPER, U.shade(U.PAPER), 0.8), U.mix(U.shade(U.WOOD), U.WOOD, 0.5)]
    return np.array(allc, np.float32), np.array(base, np.float32)


def pal_check(img, P, B, tol=12):
    a = np.asarray(img).astype(np.float32)
    op = a[..., 3] >= 250
    px = a[op][:, :3]
    if not len(px):
        return 0, 0, 0, 0
    d = np.sqrt(((px[:, None, :] - P[None]) ** 2).sum(-1)).min(1)
    db = np.sqrt(((px[:, None, :] - B[None]) ** 2).sum(-1)).min(1)
    off = px[d > tol]
    # pixel lệch có phải là pha trộn khử răng cưa (AA) giữa 2 màu bảng không?
    Q = np.unique(P.astype(int), axis=0).astype(np.float32)
    i, j = np.triu_indices(len(Q), 1)
    A, Bv = Q[i], Q[j]
    AB = Bv - A
    L2 = np.maximum((AB ** 2).sum(-1), 1e-6)
    real = 0
    for k in range(0, len(off), 256):
        o = off[k:k + 256][:, None, :]
        t = np.clip(((o - A[None]) * AB[None]).sum(-1) / L2[None], 0, 1)
        dist = np.sqrt(((A[None] + t[..., None] * AB[None] - o) ** 2).sum(-1)).min(1)
        real += int((dist > tol).sum())
    return len(px), float((db <= 2).mean() * 100), float((d > tol).mean() * 100), float(real / len(px) * 100)


def main():
    # -------- 9-slice test
    items = [("ui_panel.png", (32, 32, 32, 32), [(128, 128), (420, 140), (260, 380)]),
             ("ui_panel_dark.png", (32, 32, 32, 32), [(380, 118), (200, 300)]),
             ("ui_button_normal.png", (24, 24, 24, 24), [(120, 52), (300, 64), (192, 96)]),
             ("ui_button_pressed.png", (24, 24, 24, 24), [(120, 52), (300, 64)]),
             ("ui_button_disabled.png", (24, 24, 24, 24), [(120, 52), (300, 64)]),
             ("ui_bar_hp_frame.png", (12, 0, 12, 0), [(140, 24), (420, 24)]),
             ("ui_bar_mp_frame.png", (12, 0, 12, 0), [(140, 22), (420, 22)]),
             ("ui_bar_exp_frame.png", (8, 0, 8, 0), [(140, 16), (420, 16)])]
    sheet = Image.new("RGBA", (1400, 1100), (96, 128, 78, 255))
    dr = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT_R, 14)
    x, y, rowh = 10, 10, 0
    print("== 9-slice: corner max diff / edge-strip non-uniformity (0 = kéo giãn sạch)")
    for name, m, sizes in items:
        src = L(name)
        print(f"{name:26s} {src.size} margins L/T/R/B={m} edge_dev={edge_uniformity(src, m)}", end="")
        for (w, h) in sizes:
            o = nine(src, w, h, m)
            cd = corner_check(src, o, m)
            print(f" | {w}x{h}:corner_diff={cd}", end="")
            if x + w > 1390:
                x, y, rowh = 10, y + rowh + 26, 0
            sheet.alpha_composite(o, (x, y + 18))
            dr.text((x, y), f"{name} {w}x{h}", font=f, fill=(255, 255, 255))
            x += w + 14
            rowh = max(rowh, h + 18)
        print()
        x, y, rowh = 10, y + rowh + 26, 0
    sheet = sheet.crop((0, 0, 1400, min(1100, y + 10)))
    sheet.save(os.path.join(OUT, "test_9slice.png"))

    # -------- sizes
    print("== kích thước")
    for n in sorted(os.listdir(OUT)):
        if n.startswith("ui_") and n.endswith(".png"):
            im = Image.open(os.path.join(OUT, n))
            print(f"  {n:26s} {im.size} {im.mode}")

    # -------- palette
    P, B = palette()
    print("== bảng màu (px đục alpha>=250): n | % trùng đúng màu gốc §6 (±2) | % lệch >12 so với màu gốc+bóng/sáng §5 | % vẫn lệch sau khi loại pha trộn AA giữa 2 màu bảng")
    for n in sorted(os.listdir(OUT)):
        if n.startswith("ui_") and n.endswith(".png") and "avatar" not in n:
            cnt, exact, off, real = pal_check(L(n), P, B)
            print(f"  {n:26s} n={cnt:6d} exact={exact:5.1f}% off={off:5.2f}% off_sau_AA={real:5.2f}%")
    # avatar: chỉ khung (bỏ vòng tròn chân dung r<48)
    for c in ("chien", "muu", "cung"):
        im = L(f"ui_avatar_{c}.png")
        a = np.asarray(im).copy()
        yy, xx = np.mgrid[0:128, 0:128]
        a[np.hypot(xx - 63.5, yy - 63.5) < 49, 3] = 0
        cnt, exact, off, real = pal_check(Image.fromarray(a), P, B)
        print(f"  ui_avatar_{c}.png (khung)  n={cnt:6d} exact={exact:5.1f}% off={off:5.2f}% off_sau_AA={real:5.2f}%")

    # -------- logo ở 3 cỡ
    logo_sizes()
    # -------- preview
    make_preview()


def make_preview():
    W, H = 1280, 720
    bg = Image.new("RGBA", (W, H))
    grass = Image.open(os.path.join(ROOT, "art/map/sprites/terrain_grass.png")).convert("RGBA").resize((256, 256), Image.LANCZOS)
    road = Image.open(os.path.join(ROOT, "art/map/sprites/terrain_road.png")).convert("RGBA").resize((256, 256), Image.LANCZOS)
    for yy in range(0, H, 256):
        for xx in range(0, W, 256):
            bg.alpha_composite(grass, (xx, yy))
    rm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(rm).polygon([(0, 430), (1280, 330), (1280, 470), (0, 560)], fill=255)
    rd = Image.new("RGBA", (W, H))
    for yy in range(0, H, 256):
        for xx in range(0, W, 256):
            rd.alpha_composite(road, (xx, yy))
    bg.paste(rd, (0, 0), rm)
    for prop, pos in (("prop_house_1.png", (760, 150)), ("prop_lantern.png", (560, 300)), ("prop_well.png", (300, 210))):
        p = Image.open(os.path.join(ROOT, "art/map/sprites", prop)).convert("RGBA")
        bg.alpha_composite(p, pos)
    hero = Image.open(os.path.join(ROOT, "art/buoc2/sprites/hero_chien_nam_down.png")).convert("RGBA").crop((0, 0, 128, 128))
    sh = Image.new("RGBA", (W, H))
    ImageDraw.Draw(sh).ellipse([600, 440, 680, 462], fill=(42, 26, 18, 90))
    bg.alpha_composite(sh)
    bg.alpha_composite(hero, (576, 340))
    d = ImageDraw.Draw(bg)
    fR = lambda s: ImageFont.truetype(FONT_R, s)
    fB = lambda s: ImageFont.truetype(FONT_B, s)

    def txt(x, y, s, size, col=U.PAPER, bold=False, anchor="la", ow=3):
        d.text((x, y), s, font=(fB if bold else fR)(size), fill=col, anchor=anchor, stroke_width=ow, stroke_fill=U.OUTLINE)

    txt(640, 330, "Lưu Bị Quân", 15, U.TITLE, True, "ma")
    # player frame: panel_dark 9-slice 380x118
    pf = nine(L("ui_panel_dark.png"), 390, 136, (32, 32, 32, 32))
    bg.alpha_composite(pf, (10, 10))
    av = L("ui_avatar_chien.png").resize((96, 96), Image.LANCZOS)
    bg.alpha_composite(av, (22, 30))
    d.ellipse([96, 102, 124, 130], fill=U.OUTLINE)
    d.ellipse([98, 104, 122, 128], fill=U.WOOD)
    txt(110, 116, "12", 14, U.TITLE, True, "mm", 2)
    txt(126, 30, "Trương Dực", 16, U.TITLE, True)
    txt(372, 32, "Mãnh Tướng", 12, hx_("FF7A2A"), False, "ra", 2)

    def bar(name, x, y, w, frac, text=""):
        fr = L(f"ui_bar_{name}_frame.png")
        fi = L(f"ui_bar_{name}_fill.png")
        m = (12, 0, 12, 0) if name != "exp" else (8, 0, 8, 0)
        off = 12 if name != "exp" else 4
        f2 = nine(fr, w, fr.size[1], m)
        bg.alpha_composite(f2, (x, y))
        iw = int((w - 2 * off) * frac)
        if iw > 0:
            bg.alpha_composite(fi.resize((iw, fi.size[1]), Image.NEAREST), (x + off, y + 4))
        if text:
            txt(x + w // 2, y + fr.size[1] // 2, text, 12, U.PAPER, True, "mm", 2)

    bar("hp", 122, 52, 256, 0.72, "862 / 1200")
    bar("mp", 122, 76, 256, 0.45, "180 / 400")
    bar("exp", 122, 98, 256, 0.31)
    txt(128, 116, "Vàng 1.250", 12, U.TITLE)
    txt(250, 116, "EXP 31.0%", 12, hx_("B9A27E"))
    # logo (trên cùng giữa, thu nhỏ)
    lg = L("ui_logo.png").resize((336, 140), Image.LANCZOS)
    bg.alpha_composite(lg, (472, 2))
    # joystick
    jb = L("ui_joy_base.png")
    bg.alpha_composite(jb, (30, 490))
    bg.alpha_composite(L("ui_joy_knob.png"), (30 + 100 - 45 + 24, 490 + 100 - 45 - 18))
    # attack + 4 skills (client: atk 144, kỹ năng 100)
    c = (W - 110, H - 110)
    sk = L("ui_skill_btn.png")
    atk = sk.resize((144, 144), Image.LANCZOS)
    bg.alpha_composite(atk, (c[0] - 72, c[1] - 72))
    txt(c[0], c[1], "Đánh", 24, U.PAPER, True, "mm", 4)
    offs = [(-170, 30), (-150, -100), (-50, -170), (80, -175)]
    names = ["Trảm", "Xung", "Thiết Bích", "Nộ"]
    s100 = sk.resize((100, 100), Image.LANCZOS)
    for i, (ox, oy) in enumerate(offs):
        px, py = c[0] + ox - 50, c[1] + oy - 50
        bg.alpha_composite(s100, (px, py))
        if i != 2:
            txt(px + 50, py + 50, names[i], 15, U.PAPER, True, "mm", 3)
        else:
            cd = L("ui_skill_cd.png").resize((100, 100), Image.LANCZOS)
            # mặt nạ quạt theo chiều kim đồng hồ từ 12 giờ, 60% còn lại
            mk = Image.new("L", (400, 400), 0)
            ImageDraw.Draw(mk).pieslice([0, 0, 399, 399], -90, -90 + 360 * 0.6, fill=255)
            mk = mk.resize((100, 100), Image.LANCZOS)
            ca = np.asarray(cd).copy()
            ca[..., 3] = (ca[..., 3].astype(np.float32) * np.asarray(mk) / 255).astype(np.uint8)
            bg.alpha_composite(Image.fromarray(ca), (px, py))
            txt(px + 50, py + 50, "4s", 24, U.TITLE, True, "mm", 4)
    # paper panel + buttons (cửa sổ NPC)
    pn = nine(L("ui_panel.png"), 380, 300, (32, 32, 32, 32))
    PX, PY = 450, 170
    bg.alpha_composite(pn, (PX, PY))
    d.text((PX + 190, PY + 44), "Thợ Rèn Trương", font=fB(22), fill=U.INK, anchor="ma")
    d.line([(PX + 40, PY + 76), (PX + 340, PY + 76)], fill=U.GOLD, width=2)
    for k, line in enumerate(["Thanh đao này cần thêm 3 thỏi sắt.", "Người có muốn rèn ngay không?"]):
        d.text((PX + 40, PY + 92 + k * 26), line, font=fR(16), fill=U.INK)
    for k, (st, label) in enumerate((("normal", "Rèn"), ("pressed", "Mua"), ("disabled", "Nâng cấp"))):
        b = nine(L(f"ui_button_{st}.png"), 140 if k < 2 else 300, 52, (24, 24, 24, 24))
        bx = PX + 40 + (k % 2) * 160 if k < 2 else PX + 40
        by = PY + 160 if k < 2 else PY + 222
        bg.alpha_composite(b, (bx, by))
        col = U.TITLE if st == "pressed" else (U.PAPER if st == "normal" else hx_("D8D2C4"))
        txt(bx + b.size[0] // 2, by + 26 + (1 if st == "pressed" else 0), label, 18, col, True, "mm", 3)
    # khung điện thoại
    ph = Image.new("RGBA", (W + 80, H + 60), (24, 22, 26, 255))
    pd = ImageDraw.Draw(ph)
    pd.rounded_rectangle([0, 0, W + 79, H + 59], 46, fill=(24, 22, 26, 255), outline=(70, 66, 72, 255), width=3)
    ph.alpha_composite(bg, (40, 30))
    pd.rounded_rectangle([12, H // 2 - 30 + 30, 22, H // 2 + 30 + 30], 4, fill=(50, 48, 54, 255))
    ph.save(os.path.join(OUT, "preview_ui.png"))
    ph.resize((ph.size[0] // 2, ph.size[1] // 2), Image.LANCZOS).save(os.path.join(OUT, "preview_ui_50pct.png"))
    print("== preview", ph.size)


def logo_sizes():
    lg = L("ui_logo.png")
    W0, H0 = lg.size
    grass = Image.open(os.path.join(ROOT, "art/map/sprites/terrain_grass.png")).convert("RGBA").resize((256, 256), Image.LANCZOS)
    cw = 768 + 336 + 40
    ch = H0 + 20 + 30
    sheet = Image.new("RGBA", (cw, ch * 2), U.PANEL + (255,))
    for yy in range(ch, ch * 2, 256):
        for xx in range(0, cw, 256):
            sheet.alpha_composite(grass.crop((0, 0, min(256, cw - xx), min(256, ch * 2 - yy))), (xx, yy))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT_R, 13)
    for row in range(2):
        y0 = row * ch + 22
        x = 10
        for w in (768, 336, 200):
            im = lg.resize((w, round(H0 * w / W0)), Image.LANCZOS)
            px = x if w == 768 else 768 + 30
            py = y0 if w != 200 else y0 + 160
            sheet.alpha_composite(im, (px, py))
            d.text((px, py - 16), f"{w} px", font=f, fill=U.PAPER, stroke_width=2, stroke_fill=U.OUTLINE)
    sheet.save(os.path.join(OUT, "logo_test_sizes.png"))
    print("== logo_test_sizes", sheet.size)


def hx_(v):
    return U.hx(v) if isinstance(v, str) else tuple(v)


if __name__ == "__main__":
    main()
