"""Vẽ lớp phụ kiện (áo choàng, cờ lưng) cùng khung ảnh rig đã căn (work/rgba/<code>_<dir>_a.png), 0 credit.
Kiểu cel 2 tông + viền #2A1A12 dày 9 px như nét gốc; màu ép bảng §6 ở bước assemble.
  python tools/acc.py   -> work/rgba/acc_<code>_<dir>_{cape,flag}.png"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

Q = Path(__file__).resolve().parents[1]
RG = Q / "work/rgba"
OUT = (0x2A, 0x1A, 0x12)
LINE = 9
FONT = str(Q.parents[1] / "ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf")   # font OFL (AD: không dùng font hệ thống)


def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def shade(c, k=0.72):
    return tuple(int(v * k) for v in c)


def layer(size):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def shape(im, poly, base, shadow_poly=None, trim=None, trim_w=22):
    """Đa giác tô màu nền, dải bóng (đa giác phụ, cắt trong hình), viền hem (polyline trim), viền ngoài."""
    W, H = im.size
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    fill = Image.new("RGBA", (W, H), base + (255,))
    if shadow_poly:
        sm = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sm).polygon(shadow_poly, fill=255)
        ImageDraw.Draw(fill).bitmap((0, 0), sm, fill=shade(base) + (255,))
    if trim:
        d = ImageDraw.Draw(fill)
        d.line(trim[0], fill=trim[1] + (255,), width=trim_w, joint="curve")
        d.line([(x, y + trim_w // 2 + 3) for x, y in trim[0]], fill=OUT + (255,), width=4, joint="curve")
    a = np.asarray(m) > 127
    grown = np.asarray(m.filter(ImageFilter.MaxFilter(2 * LINE + 1))) > 127
    o = np.asarray(im).copy()
    o[grown & (o[..., 3] == 0)] = OUT + (255,)
    f = np.asarray(fill)
    o[a] = f[a]
    return Image.fromarray(o)


def pole_flag(im, pole, flag, base, trim, glyph):
    """pole: (x, y_top, y_bottom, w[, x_bottom]); flag: đa giác lá cờ; glyph đặt giữa lá cờ."""
    x, y0, y1, w = pole[:4]
    xb = pole[4] if len(pole) > 4 else x
    im = shape(im, [(x - w / 2, y0), (x + w / 2, y0), (xb + w / 2, y1), (xb - w / 2, y1)], hexc("#6B3A22"))
    im = shape(im, flag, base, trim=None)
    # viền lá cờ (dải trong) + chữ
    d = ImageDraw.Draw(im)
    xs = [p[0] for p in flag]; ys = [p[1] for p in flag]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    sz = int(min(max(xs) - min(xs), max(ys) - min(ys)) * 0.62)
    f = ImageFont.truetype(FONT, sz)
    d.text((cx, cy), glyph, font=f, fill=trim + (255,), anchor="mm", stroke_width=3, stroke_fill=OUT + (255,))
    # chóp cờ (đầu mâu nhỏ)
    im = shape(im, [(x - 14, y0 + 4), (x, y0 - 38), (x + 14, y0 + 4)], hexc("#D4A537"))
    return im


def save(im, name):
    im.save(RG / f"acc_{name}.png")
    print(name, im.getbbox())


# ---------------- Lý Giác: áo choàng xanh đậm viền vàng + cờ lưng chữ 李 ----------------
LG_CAPE, LG_TRIM = hexc("#1F4E5F"), hexc("#D4A537")
HH_CAPE, HH_TRIM = hexc("#B8322A"), hexc("#C9873A")


def capes(code, cape, trim, sizes):
    # down: sau lưng, lộ hai bên tay / chân
    W = sizes["down"]
    hem = [(222, 1000), (280, 1022), (340, 1006), (440, 1024), (540, 1006), (600, 1022), (658, 1000)]
    im = shape(layer(W), [(290, 560), (590, 560)] + hem[::-1],
               cape, shadow_poly=[(440, 560), (590, 560), (658, 1000), (440, 1030)], trim=(hem, trim))
    save(im, f"{code}_down_cape")
    # up: phủ lưng, từ vai xuống bắp chân
    W = sizes["up"]
    hem = [(282, 985), (330, 1002), (390, 990), (450, 1006), (510, 990), (570, 1002), (618, 985)]
    im = shape(layer(W), [(330, 555), (570, 555)] + hem[::-1],
               cape, shadow_poly=[(450, 555), (570, 555), (618, 985), (450, 1010)], trim=(hem, trim))
    save(im, f"{code}_up_cape")
    # side (quay phải): buông sau lưng, xoè ra sau
    W = sizes["side"]
    hem = [(232, 960), (262, 1000), (300, 1012), (352, 1000)]
    im = shape(layer(W), [(318, 560), (392, 560), (380, 760), (352, 1000)] + hem[::-1] + [(250, 820)],
               cape, shadow_poly=[(232, 960), (250, 820), (318, 560), (330, 560), (300, 1012)], trim=(hem, trim))
    save(im, f"{code}_side_cape")


def flags(code, base, trim, glyph, sizes):
    W = sizes["down"]
    save(pole_flag(layer(W), (660, 70, 760, 16), [(668, 82), (790, 96), (775, 165), (790, 236), (668, 250)], base, trim, glyph),
         f"{code}_down_flag")
    W = sizes["up"]
    save(pole_flag(layer(W), (240, 70, 760, 16), [(232, 82), (110, 96), (125, 165), (110, 236), (232, 250)], base, trim, glyph),
         f"{code}_up_flag")
    W = sizes["side"]
    save(pole_flag(layer(W), (200, 50, 760, 16, 330), [(192, 62), (70, 76), (85, 145), (70, 216), (192, 230)], base, trim, glyph),
         f"{code}_side_flag")


if __name__ == "__main__":
    def sz(code):
        return {d: Image.open(RG / f"{code}_{d}_a.png").size for d in ("down", "up", "side")}
    capes("ly_giac", LG_CAPE, LG_TRIM, sz("ly_giac"))
    flags("ly_giac", hexc("#2B2A30"), LG_TRIM, "李", sz("ly_giac"))
    capes("hoa_hung", HH_CAPE, HH_TRIM, sz("hoa_hung"))
