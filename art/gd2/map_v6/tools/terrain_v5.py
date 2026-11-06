"""terrain_v5.py — terrain vùng 5 (0 credit), hàm terrain_v2 (map_v2): nhiễu tuần hoàn + hình quấn 9 bản dời,
vẽ 1024 -> trung bình 2×2 -> 512 -> ép bảng §6. Liền mép theo cách dựng.
  guandu (đất trại nện Quan Độ) · baima (đồng cỏ khô Bạch Mã) · yanjin (bờ phù sa Diên Tân) · yanjin_river (nước Hoàng Hà vàng đục)
  tools/py tools/terrain_v5.py sprites
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terrain_v2 import (S, fbm, finish, hexrgb, layer, light, palette_from_style_guide, seam_ratio, shade,  # noqa: E402
                        speckle, tones, tufts, wrap)


def strokes(d, rnd, n, cols, L, w, ang=None, mask=None):
    """Nét ngắn rải rác (rơm, vệt nện, cỏ nằm)."""
    k = 0
    while k < n:
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if mask is not None and not mask[int(y), int(x)]:
            continue
        k += 1
        a = rnd.uniform(0, math.pi) if ang is None else ang + rnd.uniform(-0.35, 0.35)
        l = L * rnd.uniform(0.6, 1.2)
        c = rnd.choice(cols)
        x2, y2 = x + math.cos(a) * l, y + math.sin(a) * l
        wrap(d, lambda d, dx, dy, x=x, y=y, x2=x2, y2=y2, c=c: d.line((x + dx, y + dy, x2 + dx, y2 + dy), fill=c, width=w))


def guandu(rnd):
    """Đất trại nện Quan Độ: nền vàng đất sẫm #C9A35A, mảng nện sáng #C8A866 / tối #A87B2E, vệt bánh xe, rơm vãi, sỏi."""
    img = tones("#C9A35A", [("#C8A866", 0.9), ("#B9A27E", 1.25), ("#A87B2E", 1.7)], 501, 150)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    # vệt bánh xe lương: 2 cặp rãnh ngang lượn, liền mép (chu kỳ S)
    for y0 in (300, 760):
        for off in (-26, 26):
            pts = [(x, y0 + off + 22 * math.sin(2 * math.pi * x / S * 2 + y0)) for x in range(-8, S + 9, 8)]
            for dy in (-S, 0, S):
                d.line([(p[0], p[1] + dy) for p in pts], fill=hexrgb("#A87B2E"), width=14)
                d.line([(p[0], p[1] + dy - 4) for p in pts], fill=hexrgb("#D6AD68"), width=3)
    # vệt chày nện (nét ngang ngắn sẫm)
    strokes(d, rnd, 90, [hexrgb("#B9A27E"), hexrgb("#A89A7E")], 22, 3, ang=0)
    # rơm vãi
    strokes(d, rnd, 70, [hexrgb("#E0B23A"), hexrgb("#B9A27E")], 18, 3)
    speckle(im, rnd, 28, [hexrgb("#A89A7E"), hexrgb("#8C8579"), hexrgb("#9C8F85")], 4, 8)
    tufts(im, rnd, 14, [hexrgb("#B9A27E"), hexrgb("#708A40")], 12)
    return im


def baima(rnd):
    """Đồng cỏ khô Bạch Mã: thảm cỏ khô vàng dày (nét cỏ nghiêng), vài mảng đất trống #A89A7E, cỏ vàng óng #E0B23A."""
    img = tones("#C8A866", [("#C9A35A", 0.7), ("#D6AD68", 1.0), ("#B9A27E", 1.3)], 511, 140)
    bare = fbm(517, 110) > 1.55
    layer(img, bare, hexrgb("#A89A7E"))
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    grass = ~bare
    strokes(d, rnd, 900, [hexrgb("#A87B2E"), hexrgb("#C9A35A")], 16, 3, ang=-math.pi / 2 + 0.25, mask=grass)
    strokes(d, rnd, 700, [hexrgb("#E0B23A"), hexrgb("#D6AD68"), hexrgb("#E1BD6F")], 14, 3, ang=-math.pi / 2 + 0.3, mask=grass)
    tufts(im, rnd, 40, [hexrgb("#E0B23A"), hexrgb("#C8A866"), hexrgb("#B9A27E")], 20)
    speckle(im, rnd, 14, [hexrgb("#A89A7E"), hexrgb("#9C8F85")], 4, 8)
    return im


def yanjin(rnd):
    """Bờ phù sa vàng Diên Tân: đất vàng hoàng thổ #D8C3A0, phù sa ướt #C9A66B / #A89A7E, mảng nứt nẻ, gợn phù sa, vũng nước đục."""
    img = tones("#D8C3A0", [("#C9A66B", 0.85), ("#C8A866", 1.2)], 521, 150)
    w = fbm(527, 120)
    layer(img, w > 1.25, hexrgb("#A89A7E"))
    layer(img, w > 1.6, hexrgb("#C9A35A"))         # vũng nước vàng đục
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    wm = w > 1.85
    cnt = 0
    while cnt < 20:
        x, y = rnd.randrange(S), rnd.randrange(S)
        if not wm[y, x]:
            continue
        cnt += 1
        L = rnd.uniform(10, 18)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.arc((x + dx - L, y + dy - 4, x + dx + L, y + dy + 4), 200, 340, fill=hexrgb("#D8C3A0"), width=3))
    # nứt nẻ trên đất vàng khô
    dry = w < -0.3
    for _ in range(26):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if not dry[int(y), int(x)]:
            continue
        pts = [(x, y)]
        for _ in range(rnd.randint(3, 5)):
            x += rnd.uniform(-22, 22); y += rnd.uniform(-22, 22); pts.append((x, y))
        wrap(d, lambda d, dx, dy, pts=pts: d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=hexrgb("#A89A7E"), width=3))
    # gợn phù sa (cung ngắn) quanh vùng ướt
    wet = (w > 0.6) & (w < 1.2)
    cnt = 0
    while cnt < 50:
        x, y = rnd.randrange(S), rnd.randrange(S)
        if not wet[y, x]:
            continue
        cnt += 1
        L = rnd.uniform(16, 30)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.arc((x + dx - L, y + dy - 6, x + dx + L, y + dy + 6), 200, 340, fill=hexrgb("#C9A35A"), width=3))
    speckle(im, rnd, 20, [hexrgb("#A39F97"), hexrgb("#A89A7E")], 3, 7)
    tufts(im, rnd, 16, [hexrgb("#B9A27E"), hexrgb("#708A40")], 13)
    return im


def yanjin_river(rnd):
    """Nước Hoàng Hà vàng đục: nền #C9A35A, dòng chảy vệt ngang #C8A866 / #A87B2E, gợn sóng sáng #D8C3A0 (không xanh)."""
    img = tones("#C9A35A", [("#C8A866", 0.8), ("#A87B2E", 1.4)], 531, 160)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        L = rnd.uniform(30, 70)
        c = rnd.choice([hexrgb("#D8C3A0"), hexrgb("#E1BD6F")])
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L, c=c: d.arc((x + dx - L, y + dy - 7, x + dx + L, y + dy + 7), 200, 340, fill=c, width=4))
    for _ in range(40):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        L = rnd.uniform(40, 90)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.line((x + dx, y + dy, x + dx + L, y + dy), fill=hexrgb("#A87B2E"), width=3))
    return im


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([guandu, baima, yanjin, yanjin_river]):
        a = finish(fn(random.Random(505 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        sx, sy = seam_ratio(a)
        print(f"terrain_{fn.__name__}: nối ngang {sx:.2f} dọc {sy:.2f}")


if __name__ == "__main__":
    main()
