"""terrain_v7.py — terrain vùng 7 (0 credit), hàm terrain_v2 + strokes (terrain_v5): nhiễu tuần hoàn + hình quấn 9 bản dời, 1024 -> 512 -> ép §6.
  jiameng (đất đèo đá Gia Manh Quan) · luofeng (dốc rừng Lạc Phượng Pha) · bashu (thảm rừng rêu tối Ba Thục)
  tools/py tools/terrain_v7.py sprites
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terrain_v2 import (S, fbm, finish, hexrgb, layer, palette_from_style_guide, seam_ratio,  # noqa: E402
                        speckle, tones, tufts, wrap)
from terrain_v5 import strokes  # noqa: E402

H = hexrgb


def slab(d, rnd, x, y, w, h, base, dark, hi, crack):
    """Phiến đá phẳng lộ khỏi đất (đa giác lởm chởm, viền tối + mép sáng trên + 1 vết nứt)."""
    n = 9
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = rnd.uniform(0.8, 1.1)
        pts.append((math.cos(t) * w / 2 * r, math.sin(t) * h / 2 * r))
    cr = [(rnd.uniform(-w / 3, 0), rnd.uniform(-h / 4, h / 4))]
    cr.append((cr[0][0] + rnd.uniform(10, w / 3), cr[0][1] + rnd.uniform(-8, 8)))
    cr.append((cr[1][0] + rnd.uniform(8, w / 4), cr[1][1] + rnd.uniform(-8, 8)))

    def f(d, dx, dy):
        d.polygon([(x + dx + px, y + dy + py + 4) for px, py in pts], fill=H(dark))
        d.polygon([(x + dx + px, y + dy + py) for px, py in pts], fill=H(base), outline=H(dark), width=3)
        d.line([(x + dx + px * 0.8, y + dy + py * 0.8 - 2) for px, py in pts[4:8]], fill=H(hi), width=3)
        d.line([(x + dx + px, y + dy + py) for px, py in cr], fill=H(crack), width=3)
    wrap(d, f)


def jiameng(rnd):
    """Đất đèo đá Gia Manh Quan: đất sỏi xám nâu #A89A7E, mảng đường nện #C9A66B / #B9A27E, phiến đá xám lộ, đá dăm, cỏ khô."""
    img = tones("#A89A7E", [("#B9A27E", 0.7), ("#D2C3AB", 1.25), ("#9C8F85", 1.5)], 701, 140)
    layer(img, fbm(705, 50) > 2.2, H("#8C8579"))
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    # đường quân đi chéo nhẹ: 2 vệt bánh xe/vó ngựa nện (chu kỳ S)
    for y0 in (360,):
        for off in (-30, 30):
            pts = [(x, y0 + off + 26 * math.sin(2 * math.pi * x / S + 1.1)) for x in range(-8, S + 9, 8)]
            for dy in (-S, 0, S):
                d.line([(p[0], p[1] + dy) for p in pts], fill=H("#9C8F85"), width=12)
                d.line([(p[0], p[1] + dy - 4) for p in pts], fill=H("#D2C3AB"), width=3)
    for _ in range(13):
        slab(d, rnd, rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(80, 170), rnd.uniform(50, 95),
             rnd.choice(["#B4B0A8", "#B7AFA0", "#A39F97"]), "#6E6A62", "#D0CBC1", "#524D4A")
    speckle(im, rnd, 70, [H("#8C8579"), H("#9C8F85"), H("#B7AFA0")], 3, 8)
    d = ImageDraw.Draw(im)
    strokes(d, rnd, 50, [H("#C9A35A"), H("#B9A27E")], 14, 3)
    tufts(im, rnd, 28, [H("#C8A866"), H("#B9A27E"), H("#708A40")], 14)
    return im


def luofeng(rnd):
    """Dốc rừng Lạc Phượng Pha: cỏ rừng #5E8F45 + mảng lá mục #708A40 / đất #7A5230, gờ dốc ngang (đồng mức), rễ cây, lá rụng, đá nhỏ."""
    img = tones("#5E8F45", [("#6AA04B", 0.9), ("#708A40", 1.2), ("#546B34", 1.55)], 711, 130)
    dirt = fbm(716, 110) > 1.35
    layer(img, dirt, H("#7A5230"))
    layer(img, dirt & (fbm(717, 40) > 0.9), H("#8A5A34"))
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for i, y0 in enumerate((300, 820)):          # gờ dốc: bậc đất xói chạy ngang
        amp, ph = rnd.uniform(14, 26), rnd.uniform(0, 6.28)
        pts = [(x, y0 + amp * math.sin(2 * math.pi * x / S * (1 + i % 2) + ph) + 8 * math.sin(2 * math.pi * x / S * 4 + ph)) for x in range(-8, S + 9, 8)]
        for dy in (-S, 0, S):
            d.line([(p[0], p[1] + dy + 7) for p in pts], fill=H("#546B34"), width=8)
            d.line([(p[0], p[1] + dy) for p in pts], fill=H("#7A5230"), width=4)
            d.line([(p[0], p[1] + dy - 5) for p in pts], fill=H("#7DB35A"), width=3)
    # rễ cây trồi: đường cong ngắn nâu
    for _ in range(8):
        x, y, a = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(0, math.pi)
        segs = [(x, y)]
        for _ in range(4):
            a += rnd.uniform(-0.5, 0.5); x += math.cos(a) * 18; y += math.sin(a) * 18; segs.append((x, y))
        def f(d, dx, dy, segs=segs):
            d.line([(px + dx, py + dy + 2) for px, py in segs], fill=H("#5A3A22"), width=8)
            d.line([(px + dx, py + dy) for px, py in segs], fill=H("#8A5A34"), width=5)
            d.line([(px + dx, py + dy - 2) for px, py in segs], fill=H("#A0703A"), width=2)
        wrap(d, f)
    strokes(d, rnd, 260, [H("#A87B2E"), H("#C9962A"), H("#8A5A34")], 8, 4)      # lá khô rụng
    speckle(im, rnd, 26, [H("#8C8579"), H("#9C8F85")], 4, 9)
    tufts(im, rnd, 40, [H("#7DB35A"), H("#8FC266"), H("#3E8E4E")], 15)
    return im


def bashu(rnd):
    """Thảm rừng Ba Thục: rêu tối #3E8E4E / #316B2F, mảng rêu sáng #5E8F45, đất mùn #5A3A22, dương xỉ, lá mục, đá rêu."""
    img = tones("#316B2F", [("#3E8E4E", 0.6), ("#5E8F45", 1.35), ("#236830", 1.1)], 721, 120)
    humus = fbm(726, 90) > 1.5
    layer(img, humus, H("#5A3A22"))
    layer(img, humus & (fbm(727, 35) > 0.8), H("#6B4A22"))
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    strokes(d, rnd, 300, [H("#546B34"), H("#5F7838"), H("#6B4A22")], 9, 4)      # lá mục
    # đá rêu: đá xám, nửa trên phủ rêu
    for _ in range(14):
        x, y, r = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(10, 22)
        def f(d, dx, dy, x=x, y=y, r=r):
            d.ellipse((x + dx - r, y + dy - r * 0.7 + 4, x + dx + r, y + dy + r * 0.7 + 4), fill=H("#3B585C"))
            d.ellipse((x + dx - r, y + dy - r * 0.7, x + dx + r, y + dy + r * 0.7), fill=H("#6E6A62"))
            d.ellipse((x + dx - r * 0.9, y + dy - r * 0.75, x + dx + r * 0.8, y + dy + r * 0.05), fill=H("#5E8F45"))
            d.ellipse((x + dx - r * 0.55, y + dy - r * 0.6, x + dx, y + dy - r * 0.25), fill=H("#7DB35A"))
        wrap(d, f)
    # dương xỉ: lá kép xoè 5–7 nhánh
    for _ in range(26):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        fr = [(rnd.uniform(-2.6, -0.5), rnd.uniform(24, 38)) for _ in range(rnd.randint(5, 7))]
        def f(d, dx, dy, x=x, y=y, fr=fr):
            for a, L in fr:
                x1, y1 = x + dx + math.cos(a) * L, y + dy + math.sin(a) * L
                d.line((x + dx, y + dy, x1, y1), fill=H("#236830"), width=6)
            for a, L in fr:
                x1, y1 = x + dx + math.cos(a) * L, y + dy + math.sin(a) * L
                d.line((x + dx, y + dy, x1, y1), fill=H("#54A638"), width=3)
                for k in range(1, 4):
                    t = k / 4; px, py = x + dx + math.cos(a) * L * t, y + dy + math.sin(a) * L * t
                    for s in (-1, 1):
                        d.line((px, py, px + math.cos(a + s * 1.0) * 8 * (1 - t * 0.5), py + math.sin(a + s * 1.0) * 8 * (1 - t * 0.5)), fill=H("#6AA04B"), width=2)
        wrap(d, f)
    speckle(im, rnd, 16, [H("#F2C230"), H("#EFE8D8")], 2, 4)      # hoa rừng / nấm nhỏ lẻ
    return im


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([jiameng, luofeng, bashu]):
        a = finish(fn(random.Random(707 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        sx, sy = seam_ratio(a)
        print(f"terrain_{fn.__name__}: nối ngang {sx:.2f} dọc {sy:.2f}")


if __name__ == "__main__":
    main()
