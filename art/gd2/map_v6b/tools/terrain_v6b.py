"""terrain_v6b.py — terrain vùng 6 (0 credit), hàm terrain_v2 (map_v2): nhiễu tuần hoàn + hình quấn 9 bản dời,
vẽ 1024 -> trung bình 2×2 -> 512 -> ép bảng §6. Liền mép theo cách dựng.
  jiangling (bãi bến thủy trại Giang Lăng) · jiangling_river (nước Trường Giang xanh #4FA3C7)
  chibi (bờ đá đỏ Xích Bích) · chibi_river (mặt sông Xích Bích, tro trôi)
  tools/py tools/terrain_v6b.py sprites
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
from terrain_v5 import strokes  # noqa: E402


def arcs(d, rnd, n, mask, cols, Lr, h, w):
    cnt = 0
    while cnt < n:
        x, y = rnd.randrange(S), rnd.randrange(S)
        if mask is not None and not mask[y, x]:
            continue
        cnt += 1
        L = rnd.uniform(*Lr)
        c = rnd.choice(cols)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L, c=c: d.arc((x + dx - L, y + dy - h, x + dx + L, y + dy + h), 200, 340, fill=c, width=w))


def jiangling(rnd):
    """Bãi bến thủy trại: cát ẩm #C9A66B, mảng bùn #A89A7E/#927D6F, vũng nước xanh nhỏ, ván gỗ rơi, vết kéo thuyền, sỏi."""
    img = tones("#C9A66B", [("#D6AD68", 1.0), ("#B9A27E", 1.1)], 601, 140)
    w = fbm(607, 120)
    layer(img, w > 1.0, hexrgb("#A89A7E"))
    layer(img, w > 1.35, hexrgb("#927D6F"))
    layer(img, w > 1.75, hexrgb("#4FA3C7"))
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    arcs(d, rnd, 18, w > 1.95, [hexrgb("#8FD0E6")], (8, 16), 4, 3)
    # vết kéo thuyền (2 rãnh song song chéo nhẹ, quấn chu kỳ)
    for x0 in (250, 760):
        for off in (-18, 18):
            pts = [(x0 + off + 30 * math.sin(2 * math.pi * y / S), y) for y in range(-8, S + 9, 8)]
            for dx in (-S, 0, S):
                d.line([(p[0] + dx, p[1]) for p in pts], fill=hexrgb("#A89A7E"), width=10)
    # ván gỗ rơi
    for _ in range(9):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        a = rnd.uniform(-0.4, 0.4); L = rnd.uniform(40, 70)
        c = hexrgb(rnd.choice(["#A0703A", "#8A5A34"]))
        def f(d, dx, dy, x=x, y=y, a=a, L=L, c=c):
            x2, y2 = x + math.cos(a) * L, y + math.sin(a) * L
            d.line((x + dx, y + dy + 2, x2 + dx, y2 + dy + 2), fill=hexrgb("#2A1A12"), width=14)
            d.line((x + dx, y + dy, x2 + dx, y2 + dy), fill=c, width=10)
            d.line((x + dx, y + dy - 3, x2 + dx, y2 + dy - 3), fill=light(c, 0.25), width=2)
        wrap(d, f)
    strokes(d, rnd, 40, [hexrgb("#B9A27E"), hexrgb("#A89A7E")], 16, 3)
    speckle(im, rnd, 26, [hexrgb("#9C8F85"), hexrgb("#A39F97"), hexrgb("#8C8579")], 4, 8)
    tufts(im, rnd, 18, [hexrgb("#6AA04B"), hexrgb("#B9A27E")], 14)
    return im


def jiangling_river(rnd):
    """Nước Trường Giang: nền #4FA3C7, mảng sâu #2A8FA8, dòng chảy ngang, gợn sáng #8FD0E6."""
    img = tones("#4FA3C7", [("#2A8FA8", 1.15)], 611, 170)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for _ in range(45):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        L = rnd.uniform(50, 110)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.line((x + dx, y + dy, x + dx + L, y + dy), fill=hexrgb("#2A8FA8"), width=3))
    arcs(d, rnd, 80, None, [hexrgb("#8FD0E6")], (24, 60), 7, 4)
    arcs(d, rnd, 30, None, [hexrgb("#DCE3EA")], (10, 20), 4, 3)
    return im


def chibi(rnd):
    """Bờ đá đỏ Xích Bích: đá đỏ nâu #8E3B32 / #6B3A22, mặt đá sáng #C8553D, khe nứt tối, sỏi, cỏ thông lác đác, tàn tro."""
    img = tones("#8A5A34", [("#8E3B32", 0.55), ("#6B3A22", 1.0), ("#8C8579", 1.35), ("#C8553D", 1.9)], 621, 120)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    # mạch nứt đá (polyline tối)
    for _ in range(40):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        pts = [(x, y)]
        for _ in range(rnd.randint(3, 6)):
            x += rnd.uniform(-28, 28); y += rnd.uniform(-28, 28); pts.append((x, y))
        wrap(d, lambda d, dx, dy, pts=pts: d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=hexrgb("#2A1A12"), width=4))
    speckle(im, rnd, 50, [hexrgb("#8C8579"), hexrgb("#6E6A62"), hexrgb("#C8553D"), hexrgb("#A89A7E")], 5, 12)
    speckle(im, rnd, 30, [hexrgb("#524D4A"), hexrgb("#6E6A62")], 2, 4)  # tàn tro
    tufts(im, rnd, 22, [hexrgb("#5E8F45"), hexrgb("#708A40")], 14)
    return im


def chibi_river(rnd):
    """Mặt sông Xích Bích: nước #4FA3C7 sẫm hơn (#2A8FA8 nhiều), tro trôi xám, vệt dầu tối, gợn sáng."""
    img = tones("#4FA3C7", [("#2A8FA8", 0.75), ("#2C677C", 1.6)], 631, 150)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    arcs(d, rnd, 60, None, [hexrgb("#8FD0E6")], (20, 50), 6, 4)
    for _ in range(40):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        L = rnd.uniform(40, 90)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.line((x + dx, y + dy, x + dx + L, y + dy), fill=hexrgb("#2C677C"), width=3))
    speckle(im, rnd, 40, [hexrgb("#6E6A62"), hexrgb("#9C8F85"), hexrgb("#524D4A")], 2, 5)
    return im


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([jiangling, jiangling_river, chibi, chibi_river]):
        a = finish(fn(random.Random(606 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        sx, sy = seam_ratio(a)
        print(f"terrain_{fn.__name__}: nối ngang {sx:.2f} dọc {sy:.2f}")


if __name__ == "__main__":
    main()
