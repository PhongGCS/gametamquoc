#!/usr/bin/env python3
"""Sinh bộ UI kit (art/ui/) hoàn toàn bằng script — Pillow + numpy, 0 credit.

Chạy:  /opt/homebrew/bin/python3.14 art/ui/tools/make_ui.py
Ra:    art/ui/ui_*.png
"""
import colorsys
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(OUT))
SS = 4  # supersample


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


# --- STYLE_GUIDE §6
OUTLINE = hx("2A1A12")
WOOD = hx("5A3A22")
WOOD_L = hx("8A5A34")
PAPER = hx("EAD9B5")
INK = hx("2A1A12")
GOLD = hx("D4A537")
PANEL = hx("1E1612")
HP = hx("D9433A")
MP = hx("3A7FD9")
EXP = hx("E8C547")
LOCKED = hx("6E6A62")
TITLE = hx("FFD34D")
GOLD_HI = hx("FFF6C8")
BRONZE = hx("C9873A")
BOW_WOOD = hx("A0703A")
RED = hx("B8322A")
CLS = {"chien": hx("B8322A"), "muu": hx("3A6EA5"), "cung": hx("3E8E4E")}


def shade(c):
    """§5: xoay hue ~15° về phía đỏ/tím, giảm sáng ~25%."""
    r, g, b = [v / 255 for v in c]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h - 15 / 360) % 1.0 if h < 0.5 else (h + 15 / 360) % 1.0
    v *= 0.75
    return tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(h, min(1, s * 1.05), v))


def hi(c, k=0.28):
    return tuple(int(round(v + (255 - v) * k)) for v in c)


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def down(arr_rgba, w, h):
    im = Image.fromarray(np.clip(arr_rgba, 0, 255).astype(np.uint8), "RGBA")
    # premultiply-safe downsample
    a = np.asarray(im).astype(np.float32)
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    pim = Image.fromarray(pm.astype(np.uint8), "RGBA").resize((w, h), Image.BOX)
    p = np.asarray(pim).astype(np.float32)
    alpha = p[..., 3:4]
    rgb = np.where(alpha > 0, p[..., :3] * 255.0 / np.maximum(alpha, 1), 0)
    out = np.concatenate([rgb, alpha], -1)
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), "RGBA")


def grid(w, h):
    ys, xs = np.mgrid[0:h * SS, 0:w * SS].astype(np.float32)
    return (xs + 0.5) / SS, (ys + 0.5) / SS


def rr_mask(x, y, w, h, r, inset=0.0):
    """Mặt nạ hình chữ nhật bo góc (tọa độ 1x, tính trên lưới SS)."""
    x0, y0, x1, y1 = inset, inset, w - inset, h - inset
    rr = max(r - inset, 0.01)
    cx = np.clip(x, x0 + rr, x1 - rr)
    cy = np.clip(y, y0 + rr, y1 - rr)
    inside = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    return inside & (((x - cx) ** 2 + (y - cy) ** 2) <= rr * rr)


def paint(canvas, mask, col, a=255):
    canvas[mask, 0] = col[0]
    canvas[mask, 1] = col[1]
    canvas[mask, 2] = col[2]
    canvas[mask, 3] = a


def blank(w, h):
    return np.zeros((h * SS, w * SS, 4), np.float32)


# =================================================================== PANEL 9-slice
def make_panel(dark=False):
    W = H = 128
    M = 32
    c = blank(W, H)
    x, y = grid(W, H)
    d = np.minimum(np.minimum(x, y), np.minimum(W - x, H - y))  # khoảng cách tới mép (miter)
    outer = rr_mask(x, y, W, H, 10)
    prof = [  # (d_from, d_to, color)
        (0, 2.5, OUTLINE),
        (2.5, 4, hi(WOOD_L, 0.18)),
        (4, 9, WOOD_L),
        (9, 10, shade(WOOD_L)),
        (10, 14, WOOD),
        (14, 15, OUTLINE),
        (15, 16, hi(GOLD, 0.35)),
        (16, 17.5, GOLD),
        (17.5, 18.5, OUTLINE),
    ]
    for a, b, col in prof:
        paint(c, outer & (d >= a) & (d < b), col)
    # đường vân gỗ dọc theo khung (chỉ phụ thuộc d => kéo giãn không méo)
    paint(c, outer & (d >= 6.2) & (d < 6.9), mix(WOOD_L, WOOD, 0.45))
    paint(c, outer & (d >= 11.6) & (d < 12.2), mix(WOOD, WOOD_L, 0.5))
    # mối ghép chéo ở 4 góc
    diag = (np.abs(x - y) < 0.55) | (np.abs((W - x) - y) < 0.55) | (np.abs(x - (H - y)) < 0.55) | (np.abs((W - x) - (H - y)) < 0.55)
    paint(c, outer & diag & (d >= 2.5) & (d < 14), shade(WOOD))
    # lòng: giấy cổ hoặc nền tối
    inner = outer & (d >= 18.5)
    if dark:
        paint(c, inner, PANEL, 230)
        sh = inner & (d < 22)
        t = np.clip((22 - d) / 3.5, 0, 1)
        c[sh, 0:3] = np.array(PANEL, np.float32)
        c[sh, 3] = 230 + 25 * t[sh]
    else:
        paint(c, inner, PAPER)
        t = np.clip((24 - d) / 5.5, 0, 1)[inner][:, None]  # bóng mép giấy (phụ thuộc d)
        base = np.array(PAPER, np.float32)
        dk = np.array(mix(PAPER, shade(PAPER), 0.8), np.float32)
        c[inner, 0:3] = base * (1 - t) + dk * t
    # nẹp đồng góc (nằm trọn trong vùng góc M×M)
    img = down(c, W, H)
    dr = ImageDraw.Draw(img)
    for (cx, cy, sx, sy) in [(0, 0, 1, 1), (W, 0, -1, 1), (0, H, 1, -1), (W, H, -1, -1)]:
        def P(px, py):
            return (cx + sx * px, cy + sy * py)
        poly = [P(1, 1), P(27, 1), P(27, 7), P(8, 7), P(8, 27), P(1, 27)]
        dr.polygon(poly, fill=OUTLINE)
        poly2 = [P(2.5, 2.5), P(25.5, 2.5), P(25.5, 5.5), P(6.5, 5.5), P(6.5, 25.5), P(2.5, 25.5)]
        dr.polygon(poly2, fill=GOLD)
        dr.line([P(3, 3), P(25, 3)], fill=hi(GOLD, 0.35))
        dr.line([P(3, 3), P(3, 25)], fill=hi(GOLD, 0.35))
        # đinh tán
        rx, ry = P(4.5, 4.5)
        dr.ellipse([rx - 2.5, ry - 2.5, rx + 2.5, ry + 2.5], fill=OUTLINE)
        dr.ellipse([rx - 1.5, ry - 1.5, rx + 1.5, ry + 1.5], fill=BRONZE)
    # bo góc ngoài lại sau khi vẽ nẹp
    m = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, W * SS - 1, H * SS - 1], 10 * SS, fill=255)
    m = m.resize((W, H), Image.BOX)
    a = np.minimum(np.asarray(img)[..., 3], np.asarray(m))
    arr = np.asarray(img).copy()
    arr[..., 3] = a
    return Image.fromarray(arr), (M, M, M, M)


# =================================================================== BUTTON 9-slice
def make_button(state):
    W, H = 192, 64
    M = (24, 24, 24, 24)
    c = blank(W, H)
    x, y = grid(W, H)
    outer = rr_mask(x, y, W, H, 14)
    if state == "normal":
        rim, rim_hi, fill, fill_hi, fill_sh = GOLD, hi(GOLD, 0.35), WOOD_L, BOW_WOOD, shade(WOOD_L)
    elif state == "pressed":
        rim, rim_hi, fill, fill_hi, fill_sh = TITLE, hi(TITLE, 0.4), WOOD, WOOD, shade(WOOD)
    else:
        rim, rim_hi, fill, fill_hi, fill_sh = shade(LOCKED), LOCKED, LOCKED, hi(LOCKED, 0.12), shade(LOCKED)
    paint(c, outer, OUTLINE)
    m2 = rr_mask(x, y, W, H, 14, 3)
    paint(c, m2, rim)
    paint(c, m2 & (y < 5), rim_hi)
    m3 = rr_mask(x, y, W, H, 14, 5.5)
    paint(c, m3, OUTLINE)
    m4 = rr_mask(x, y, W, H, 14, 6.5)
    paint(c, m4, fill)
    if state == "pressed":
        # bóng đổ trong ở mép trên (cảm giác lún xuống)
        paint(c, m4 & (y < 12), shade(WOOD))
        paint(c, m4 & (y >= 12) & (y < 14), mix(shade(WOOD), WOOD, 0.5))
    else:
        paint(c, m4 & (y < 22), fill_hi)
        paint(c, m4 & (y >= H - 14), fill_sh)
        paint(c, m4 & (y >= 8.5) & (y < 10) & (x > 16) & (x < W - 16), hi(fill_hi, 0.22))
    img = down(c, W, H)
    # (không đặt chi tiết trong dải giữa 24..40 để kéo giãn dọc không méo)
    return img, M


# =================================================================== JOYSTICK
def ring(c, r, a, b, col, alpha=255, cx=0, cy=0):
    m = (r >= a) & (r < b)
    paint(c, m, col, alpha)


def make_joy_base():
    S = 200
    c = blank(S, S)
    x, y = grid(S, S)
    r = np.hypot(x - S / 2, y - S / 2)
    ring(c, r, 0, 84, PANEL, 150)
    ring(c, r, 54, 55.5, GOLD, 90)
    ring(c, r, 84, 85, OUTLINE)
    ring(c, r, 85, 93, WOOD)
    m = (r >= 85) & (r < 93) & (y < S / 2 - 20)
    paint(c, m, WOOD_L)
    ring(c, r, 88.6, 89.4, mix(WOOD, WOOD_L, 0.5))
    ring(c, r, 93, 94, OUTLINE)
    ring(c, r, 94, 97, GOLD)
    m = (r >= 94) & (r < 97) & (y < S / 2 - 30)
    paint(c, m, hi(GOLD, 0.35))
    ring(c, r, 97, 100, OUTLINE)
    img = down(c, S, S)
    dr = ImageDraw.Draw(img, "RGBA")
    cxy = S / 2
    for ang in (0, 90, 180, 270):
        v = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        o = np.array([-v[1], v[0]])
        tip = cxy + v * 76
        p = [tuple(tip), tuple(tip - v * 13 + o * 9), tuple(tip - v * 13 - o * 9)]
        po = [tuple(tip + v * 1.6), tuple(tip - v * 14.5 + o * 11), tuple(tip - v * 14.5 - o * 11)]
        dr.polygon(po, fill=OUTLINE + (255,))
        dr.polygon(p, fill=GOLD + (255,))
    dr.ellipse([cxy - 5, cxy - 5, cxy + 5, cxy + 5], fill=GOLD + (140,))
    return img


def make_joy_knob():
    S = 90
    c = blank(S, S)
    x, y = grid(S, S)
    r = np.hypot(x - S / 2, y - S / 2)
    ring(c, r, 0, 45, OUTLINE)
    ring(c, r, 0, 42, GOLD)
    paint(c, (r < 42) & ((x - S / 2) + (y - S / 2) < -20), hi(GOLD, 0.35))
    ring(c, r, 0, 38.5, OUTLINE)
    ring(c, r, 0, 37, shade(WOOD_L))
    r2 = np.hypot(x - S / 2 + 4, y - S / 2 + 4)
    paint(c, (r < 37) & (r2 < 31), WOOD_L)
    # vòng rãnh cầm
    paint(c, (r >= 20) & (r < 21.5), WOOD)
    paint(c, (r >= 21.5) & (r < 22.3) & (r2 < 31), hi(WOOD_L, 0.2))
    r3 = np.hypot(x - S / 2 + 14, y - S / 2 + 14)
    paint(c, r3 < 4, hi(WOOD_L, 0.3))
    return down(c, S, S)


# =================================================================== SKILL BUTTON
def make_skill():
    S = 120
    c = blank(S, S)
    x, y = grid(S, S)
    r = np.hypot(x - S / 2, y - S / 2)
    up = (x - S / 2) + (y - S / 2) < -25
    ring(c, r, 0, 60, OUTLINE)
    ring(c, r, 0, 57, GOLD)
    paint(c, (r < 57) & up, hi(GOLD, 0.35))
    ring(c, r, 0, 54, OUTLINE)
    ring(c, r, 0, 53, WOOD)
    paint(c, (r < 53) & up, WOOD_L)
    ring(c, r, 0, 47, OUTLINE)
    ring(c, r, 0, 46, GOLD)
    ring(c, r, 0, 44.5, OUTLINE)
    ring(c, r, 0, 44, shade(WOOD))
    # lòng gỗ trầm, sáng hơn ở giữa: chữ/icon nổi, lớp hồi chiêu tối hẳn lên khi phủ
    paint(c, r < 30, mix(shade(WOOD), WOOD, 0.5))
    img = down(c, S, S)
    dr = ImageDraw.Draw(img)
    for ang in (45, 135, 225, 315):
        px = S / 2 + np.cos(np.radians(ang)) * 50.2
        py = S / 2 + np.sin(np.radians(ang)) * 50.2
        dr.ellipse([px - 3.5, py - 3.5, px + 3.5, py + 3.5], fill=OUTLINE)
        dr.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=GOLD)
    return img


def make_skill_cd():
    S = 120
    c = blank(S, S)
    x, y = grid(S, S)
    r = np.hypot(x - S / 2, y - S / 2)
    ring(c, r, 0, 44, PANEL, 178)
    return down(c, S, S)


# =================================================================== BARS
def make_bar(col, inner_h, W=256):
    B = 4
    H = inner_h + 2 * B
    c = blank(W, H)
    x, y = grid(W, H)
    rad = min(6, H / 2)
    paint(c, rr_mask(x, y, W, H, rad), OUTLINE)
    m = rr_mask(x, y, W, H, rad, 1)
    paint(c, m, WOOD)
    paint(c, m & (y < 2.2), WOOD_L)
    paint(c, rr_mask(x, y, W, H, rad, 3), GOLD)
    paint(c, rr_mask(x, y, W, H, rad, 3.0) & (y < 4) & (y >= 3), hi(GOLD, 0.35))
    paint(c, (x >= B) & (x < W - B) & (y >= B) & (y < H - B), PANEL)
    paint(c, (x >= B) & (x < W - B) & (y >= B) & (y < B + 1.5), OUTLINE)  # bóng trong
    frame = down(c, W, H)
    dr = ImageDraw.Draw(frame)
    # đinh tán hai đầu (trong lề 12px)
    if H >= 20:
        for sx in (6.5, W - 6.5):
            dr.ellipse([sx - 2.5, H / 2 - 2.5, sx + 2.5, H / 2 + 2.5], fill=OUTLINE)
            dr.ellipse([sx - 1.5, H / 2 - 1.5, sx + 1.5, H / 2 + 1.5], fill=TITLE)
        # vùng trong bắt đầu x=12 cho bar có đinh: che lại phần trong 4..12 bằng gỗ
        arr = np.asarray(frame).copy()
        for xs in (range(B, 12), range(W - 12, W - B)):
            for xx in xs:
                arr[B:H - B, xx, :3] = WOOD
                arr[B:H - B, xx, 3] = 255
        frame = Image.fromarray(arr)
        dr = ImageDraw.Draw(frame)
        for sx in (6.5, W - 6.5):
            dr.ellipse([sx - 3, H / 2 - 3, sx + 3, H / 2 + 3], fill=OUTLINE)
            dr.ellipse([sx - 2, H / 2 - 2, sx + 2, H / 2 + 2], fill=TITLE)
        dr.line([(11, B), (11, H - B - 1)], fill=OUTLINE)
        dr.line([(W - 12, B), (W - 12, H - B - 1)], fill=OUTLINE)
        inner = (12, B, W - 24, inner_h)
    else:
        inner = (B, B, W - 2 * B, inner_h)
    # fill: 32 × inner_h, đồng nhất theo trục x
    fw = 32
    f = np.zeros((inner_h, fw, 4), np.uint8)
    f[..., 3] = 255
    f[..., :3] = col
    hcut = max(1, int(round(inner_h * 0.35)))
    f[:hcut, :, :3] = hi(col, 0.3)
    f[0, :, :3] = hi(col, 0.5)
    if inner_h >= 10:
        f[-2:, :, :3] = shade(col)
    else:
        f[-1:, :, :3] = shade(col)
    return frame, Image.fromarray(f, "RGBA"), inner


# =================================================================== AVATAR
def make_avatar(cls):
    S = 128
    R = 64
    c = blank(S, S)
    x, y = grid(S, S)
    r = np.hypot(x - R, y - R)
    up = (x - R) + (y - R) < -30
    ring(c, r, 0, 64, OUTLINE)
    ring(c, r, 0, 61, GOLD)
    paint(c, (r < 61) & up, hi(GOLD, 0.35))
    ring(c, r, 0, 58, OUTLINE)
    ring(c, r, 0, 57, WOOD)
    paint(c, (r < 57) & up, WOOD_L)
    ring(c, r, 0, 51, OUTLINE)
    ring(c, r, 0, 50, GOLD)
    ring(c, r, 0, 48.5, OUTLINE)
    ring(c, r, 0, 48, shade(CLS[cls]))
    paint(c, (r < 48) & (y < R - 6), CLS[cls])
    frame = down(c, S, S)
    # chân dung: ô đầu tiên (đi xuống, frame 0) của sheet @2x đã duyệt
    sheet = Image.open(os.path.join(ROOT, "art/buoc2/sprites", f"hero_{cls}_nam_down@2x.png")).convert("RGBA")
    cell = sheet.crop((0, 0, 256, 256))
    box = {"chien": (64, 38, 194, 168), "muu": (64, 38, 194, 168), "cung": (64, 38, 194, 168)}[cls]
    head = cell.crop(box).resize((112, 112), Image.LANCZOS)
    port = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    port.alpha_composite(head, (R - 56, R - 50))
    mk = Image.new("L", (S * SS, S * SS), 0)
    ImageDraw.Draw(mk).ellipse([R * SS - 48 * SS, R * SS - 48 * SS, R * SS + 48 * SS, R * SS + 48 * SS], fill=255)
    mk = mk.resize((S, S), Image.BOX)
    pa = np.asarray(port).copy()
    pa[..., 3] = (pa[..., 3].astype(np.float32) * np.asarray(mk) / 255).astype(np.uint8)
    out = frame.copy()
    out.alpha_composite(Image.fromarray(pa))
    # viền trong vẽ lại trên cùng cho sạch mép chân dung
    c2 = blank(S, S)
    ring(c2, r, 48, 48.6, OUTLINE)
    out.alpha_composite(down(c2, S, S))
    return out


# =================================================================== LOGO
def dilate(mask, rad):
    out = mask.copy()
    h, w = mask.shape
    R = int(np.ceil(rad))
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            dd = np.hypot(dx, dy)
            if dd > rad + 0.5:
                continue
            k = np.clip(rad + 0.5 - dd, 0, 1)
            sh = np.zeros_like(mask)
            ys0, ys1 = max(0, dy), min(h, h + dy)
            xs0, xs1 = max(0, dx), min(w, w + dx)
            sh[ys0:ys1, xs0:xs1] = mask[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            out = np.maximum(out, sh * k)
    return out


FONT_DIR = os.path.join(OUT, "fonts")
BRUSH_FONTS = [  # OFL, google/fonts — ưu tiên theo thứ tự, lấy font đầu tiên có đủ glyph
    os.path.join(FONT_DIR, "mashanzheng", "MaShanZheng-Regular.ttf"),
    os.path.join(FONT_DIR, "zhimangxing", "ZhiMangXing-Regular.ttf"),
]
SUB_FONT = os.path.join(FONT_DIR, "bevietnampro", "BeVietnamPro-Bold.ttf")
WENKAI = os.path.join(FONT_DIR, "lxgwwenkaitc", "LXGWWenKaiTC-Medium.ttf")  # OFL, có 國 phồn thể
# "mashan": Ma Shan Zheng + 國 ghép (回-khung + 或) | "wenkai": cả 4 chữ bằng LXGW WenKai TC + mép mực loang
LOGO_MODE = os.environ.get("LOGO_MODE", "wenkai")
MAIN_TEXT = "英雄三國"
SUB_TEXT = "ANH HÙNG TAM QUỐC"


def has_glyphs(path, text):
    """Trả về list ký tự THIẾU (so ảnh glyph với glyph .notdef của U+E000/U+10FFFD)."""
    f = ImageFont.truetype(path, 64)

    def g(ch):
        im = Image.new("L", (140, 140))
        ImageDraw.Draw(im).text((20, 20), ch, font=f, fill=255)
        return im.tobytes()
    nd = {g(""), g("\U0010fffd")}
    empty = Image.new("L", (140, 140)).tobytes()
    return [ch for ch in text if ch != " " and (g(ch) in nd or g(ch) == empty)]


def pick_brush():
    """Font OFL đầu tiên có đủ glyph; nếu cả hai thiếu 國 (font giản thể) thì lấy font đầu và ghép 國 = 囗 + 或."""
    for p in BRUSH_FONTS:
        if os.path.exists(p) and not has_glyphs(p, MAIN_TEXT):
            return p, []
    p = BRUSH_FONTS[0]
    miss = has_glyphs(p, MAIN_TEXT)
    if set(miss) - {"國"} or has_glyphs(p, "囗或"):
        raise SystemExit(f"Font thiếu glyph không ghép được: {miss}")
    return p, miss


def _outer_frame(src):
    """Giữ lại khung ngoài (thành phần liên thông chứa nét trái ở hàng giữa) và trả bbox lòng khung."""
    b = (np.asarray(src) > 110).astype(np.uint8) * 255
    h, w = b.shape
    pad = Image.fromarray(np.pad(b, 2)).copy()
    row = np.asarray(pad)[h // 2 + 2]
    x = int(np.nonzero(row)[0][0])
    ImageDraw.floodfill(pad, (x, h // 2 + 2), 128)
    fr = np.asarray(pad) == 128
    bg = Image.fromarray(np.where(np.asarray(pad) == 0, 0, 255).astype(np.uint8)).copy()
    ImageDraw.floodfill(bg, (0, 0), 60)
    hole = (np.asarray(bg) != 60) & ~fr
    ys, xs = np.nonzero(hole)
    frm = Image.fromarray((fr * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    out = Image.fromarray(np.minimum(np.pad(np.asarray(src), 2), np.asarray(frm)))
    return out, (xs.min(), xs.max(), ys.min(), ys.max())


def brush_glyph(path, ch, size, fill=0.86):
    """Mặt nạ glyph (L, cắt sát bbox). Nếu font thiếu 國 phồn thể: lấy KHUNG NGOÀI của 回 (khung cân, nét đáy nhẹ
    hơn 囗) rồi đặt 或 của chính font vào lòng, chiếm ~86% lòng khung, bù độ đậm nét (OFL cho phép sửa đổi)."""
    def g(c, sz=size):
        f = ImageFont.truetype(path, sz)
        im = Image.new("L", (sz * 2, sz * 2), 0)
        ImageDraw.Draw(im).text((sz // 2, sz // 2), c, font=f, fill=255)
        return im.crop(im.getbbox())
    if ch != "國" or has_glyphs(path, "國") != ["國"]:
        return g(ch)
    fr, (x0, x1, y0, y1) = _outer_frame(g("回"))
    iw, ih = int((x1 - x0) * fill), int((y1 - y0) * fill)
    inner = g("或", int(size * 0.66)).resize((iw, ih), Image.LANCZOS)
    k = max(3, int(round(size / 300 * 3)) | 1)
    inner = inner.filter(ImageFilter.MaxFilter(k))
    fr.paste(255, (x0 + (x1 - x0 - iw) // 2, y0 + (y1 - y0 - ih) // 2), inner)
    return fr.crop(fr.getbbox())


def _shift(a, dx, dy):
    o = np.zeros_like(a)
    h, w = a.shape
    o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return o


class _Comp:
    def __init__(self, w, h):
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)

    def over(self, col, a):
        a = np.clip(a, 0, 1)
        self.rgb = self.rgb * (1 - a[..., None]) + np.array(col, np.float32) * a[..., None]
        self.a = self.a * (1 - a) + a

    def image(self):
        a = self.a[..., None]
        # rgb đã là màu "phủ lên nền 0" => chia lại alpha để ra màu thẳng
        rgb = np.where(a > 0, self.rgb / np.maximum(a, 1e-4), 0)
        return Image.fromarray(np.clip(np.dstack([rgb, self.a * 255]) + 0.5, 0, 255).astype(np.uint8), "RGBA")


def _ink_rough(m, K, seed=7):
    """Mép nét kiểu mực loang / bút khô: làm mờ mặt nạ rồi cắt ngưỡng với nhiễu tần thấp + cao."""
    rng = np.random.default_rng(seed)
    h, w = m.shape
    def noise(scale):
        n = rng.random((h // scale + 2, w // scale + 2)).astype(np.float32)
        return np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w + 2 * scale, h + 2 * scale), Image.BICUBIC))[scale:scale + h, scale:scale + w].astype(np.float32) / 255
    n = 0.6 * noise(6 * K) + 0.4 * noise(2 * K) - 0.5
    bl = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6 * K))).astype(np.float32) / 255
    v = bl + n * 0.42
    return np.clip((v - 0.5) * 6 + 0.5, 0, 1)


def make_logo(mode=None):
    mode = mode or LOGO_MODE
    W, H = 768, 320
    K = 2
    if mode == "wenkai":
        if has_glyphs(WENKAI, MAIN_TEXT):
            raise SystemExit("WenKai thiếu glyph")
        brush, composed = WENKAI, []
    else:
        brush, composed = pick_brush()
    # ---- dòng chính 英雄三國 (thư pháp bút lông, OFL) — đặt từng chữ
    tm = Image.new("L", (W * K, H * K), 0)
    fs = 210
    while True:
        gl = [brush_glyph(brush, ch, fs * K) for ch in MAIN_TEXT]
        gap = int(fs * K * 0.06)
        tw = sum(g.size[0] for g in gl) + gap * (len(gl) - 1)
        th = max(g.size[1] for g in gl)
        if tw / K <= W - 2 * 40 and th / K <= 180:
            break
        fs -= 4
    ox = (W * K - tw) // 2
    oy = 18 * K
    x = ox
    for g in gl:
        tm.paste(255, (x, oy + (th - g.size[1]) // 2), g)
        x += g.size[0] + gap
    bb = (0, 0, tw, th)
    main_bottom = (oy + bb[3]) / K
    m = np.asarray(tm).astype(np.float32) / 255
    if mode == "wenkai":
        m = _ink_rough(dilate(m, 1.5 * K), K)  # khải thư mềm → làm đậm + mép mực loang
        red = _ink_rough(dilate(m, 6.5 * K), K, 11)
        dark = dilate(red, 4 * K)
        C = _Comp(W * K, H * K)
        C.over(OUTLINE, _shift(dark, 6 * K, 9 * K) * 0.65)  # bóng đổ đậm hơn
    else:
        red = dilate(m, 5 * K)
        dark = dilate(red, 3 * K)
        C = _Comp(W * K, H * K)
        C.over(OUTLINE, _shift(dark, 5 * K, 7 * K) * 0.55)  # bóng đổ
    C.over(OUTLINE, dark)
    C.over(RED, red)
    C.over(hi(RED, 0.25), np.clip(red - _shift(red, 0, 3 * K), 0, 1) * 0.9 * (1 - m))
    yy = np.mgrid[0:H * K, 0:W * K][0]
    mid = oy + th * 0.6
    C.over(TITLE, m)
    C.over(EXP, m * (yy > mid))
    C.over(BRONZE, np.clip(m - _shift(m, 0, -5 * K), 0, 1) * 0.85)
    C.over(GOLD_HI, np.clip(m - _shift(m, 0, 4 * K), 0, 1) * 0.9)

    # ---- dòng phụ: dải lụa đỏ son + "ANH HÙNG TAM QUỐC" (Be Vietnam Pro Bold, OFL)
    sf = ImageFont.truetype(SUB_FONT, 30 * K)
    track = 5 * K
    widths = [ImageDraw.Draw(tm).textlength(ch, font=sf) for ch in SUB_TEXT]
    sw = sum(widths) + track * (len(SUB_TEXT) - 1)
    ry0 = int(max(main_bottom + 10, 236)) * K
    ry1 = ry0 + 50 * K
    rx0 = int((W * K - sw) / 2 - 34 * K)
    rx1 = int((W * K + sw) / 2 + 34 * K)
    rib = Image.new("L", (W * K, H * K), 0)
    rd = ImageDraw.Draw(rib)
    cy = (ry0 + ry1) / 2
    notch = 16 * K
    rd.polygon([(rx0 - 22 * K, ry0), (rx1 + 22 * K, ry0), (rx1 + 22 * K - notch, cy), (rx1 + 22 * K, ry1),
                (rx0 - 22 * K, ry1), (rx0 - 22 * K + notch, cy)], fill=255)
    rbm = np.asarray(rib).astype(np.float32) / 255
    rbo = dilate(rbm, 3 * K)
    gold_line = np.zeros_like(rbm)
    inner = Image.new("L", (W * K, H * K), 0)
    ImageDraw.Draw(inner).rectangle([rx0 - 4 * K, ry0 + 5 * K, rx1 + 4 * K, ry1 - 5 * K], outline=255, width=2 * K)
    gold_line = np.asarray(inner).astype(np.float32) / 255 * rbm
    C.over(OUTLINE, _shift(rbo, 4 * K, 5 * K) * 0.5)
    C.over(OUTLINE, rbo)
    C.over(RED, rbm)
    C.over(shade(RED), rbm * (yy > cy + 10 * K))
    C.over(GOLD, gold_line)
    sm = Image.new("L", (W * K, H * K), 0)
    sd = ImageDraw.Draw(sm)
    x = (W * K - sw) / 2
    sbb = sd.textbbox((0, 0), "HÙNG QUỐC", font=sf)
    ty = cy - (sbb[1] + sbb[3]) / 2 + 1 * K
    for ch, wch in zip(SUB_TEXT, widths):
        sd.text((x, ty), ch, font=sf, fill=255)
        x += wch + track
    smm = np.asarray(sm).astype(np.float32) / 255
    C.over(OUTLINE, dilate(smm, 2.5 * K))
    C.over(TITLE, smm)
    C.over(EXP, smm * (yy > cy + 3 * K))
    big = C.image()
    out = big.resize((W, H), Image.BOX)
    return out, out.getbbox(), (brush, composed)


# =================================================================== MAIN
def main():
    res = {}
    p, m = make_panel(False)
    p.save(os.path.join(OUT, "ui_panel.png"))
    res["ui_panel.png"] = m
    p, m = make_panel(True)
    p.save(os.path.join(OUT, "ui_panel_dark.png"))
    res["ui_panel_dark.png"] = m
    for st in ("normal", "pressed", "disabled"):
        b, m = make_button(st)
        b.save(os.path.join(OUT, f"ui_button_{st}.png"))
        res[f"ui_button_{st}.png"] = m
    make_joy_base().save(os.path.join(OUT, "ui_joy_base.png"))
    make_joy_knob().save(os.path.join(OUT, "ui_joy_knob.png"))
    make_skill().save(os.path.join(OUT, "ui_skill_btn.png"))
    make_skill_cd().save(os.path.join(OUT, "ui_skill_cd.png"))
    for name, col, ih in (("hp", HP, 16), ("mp", MP, 14), ("exp", EXP, 8)):
        fr, fi, inner = make_bar(col, ih)
        fr.save(os.path.join(OUT, f"ui_bar_{name}_frame.png"))
        fi.save(os.path.join(OUT, f"ui_bar_{name}_fill.png"))
        res[f"ui_bar_{name}"] = inner
    for cls in ("chien", "muu", "cung"):
        make_avatar(cls).save(os.path.join(OUT, f"ui_avatar_{cls}.png"))
    lg, bbx, brush = make_logo()
    lg.save(os.path.join(OUT, "ui_logo.png"))
    res["logo_bbox"] = bbx
    res["logo_mode"] = LOGO_MODE
    res["logo_brush_font"] = os.path.relpath(brush[0], OUT)
    res["logo_composed_glyphs"] = brush[1]
    for p in BRUSH_FONTS:
        if os.path.exists(p):
            res["glyph_missing " + os.path.basename(p)] = has_glyphs(p, MAIN_TEXT)
    res["glyph_missing LXGWWenKaiTC-Medium"] = has_glyphs(WENKAI, MAIN_TEXT)
    res["glyph_missing BeVietnamPro-Bold"] = has_glyphs(SUB_FONT, SUB_TEXT)
    for k, v in res.items():
        print(k, v)


if __name__ == "__main__":
    main()
