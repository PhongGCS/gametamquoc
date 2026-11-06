"""terrain_v5b.py <out_dir> — 2 texture nền vùng 5 (0 credit), liền mép tuyệt đối (nhiễu tuần hoàn FFT + hình vẽ quấn 9 bản dời).
wuchao: đất kho lương Ô Sào cháy xém — đất khô #C8A866, mảng tro/than loang, hạt lương vãi, rơm cháy, vài đốm than hồng.
ye_snow: tuyết thành Nghiệp — trắng ngà #EFE8D8 + bóng xám bạc, vết bánh xe chạy ngang (lộ đất bùn), mảng đất lộ, lấp lánh."""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tlib import N, S, fbm, layer, wrap, tufts, speckle, finish, tones, palette_from_style_guide  # noqa
from proc_terrain import hexrgb, light, shade  # noqa


def wuchao(rnd):
    img = tones("#C8A866", [("#C9A66B", 0.9), ("#A89A7E", 1.2)], 501, 140)
    m = fbm(503, 150)
    layer(img, m > 0.55, hexrgb("#9C8F85"))          # tro nhạt rìa vết cháy
    layer(img, m > 0.85, hexrgb("#6E6A62"))          # tro
    layer(img, (m > 1.15) & (fbm(504, 50) > -0.2), hexrgb("#524D4A"))   # than
    layer(img, (m > 1.5) & (fbm(505, 40) > 0.3), hexrgb("#2B2321"))     # lõi cháy đen
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    # hạt lương vãi (cụm nhỏ) ở chỗ chưa cháy
    cnt = 0
    while cnt < 70:
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if m[int(y), int(x)] > 0.5:
            continue
        cnt += 1
        for _ in range(rnd.randint(3, 7)):
            gx, gy = x + rnd.uniform(-14, 14), y + rnd.uniform(-9, 9)
            c = rnd.choice([hexrgb("#E0B23A"), hexrgb("#F3DFA8"), hexrgb("#E0B23A")])
            wrap(d, lambda d, dx, dy, gx=gx, gy=gy, c=c: (d.ellipse((gx + dx - 4, gy + dy - 3, gx + dx + 4, gy + dy + 3), fill=shade(c, 0.75)),
                                                          d.ellipse((gx + dx - 3, gy + dy - 3, gx + dx + 2, gy + dy + 1), fill=c)))
    # rơm vụn: chưa cháy (vàng) ngoài, cháy (đen) trong vết
    for i in range(110):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        burnt = m[int(y), int(x)] > 0.85
        c = hexrgb("#2B2321") if burnt else rnd.choice([hexrgb("#C9A35A"), hexrgb("#E0B23A")])
        a = rnd.uniform(0, math.pi); L = rnd.uniform(8, 18)
        x2, y2 = x + math.cos(a) * L, y + math.sin(a) * L
        wrap(d, lambda d, dx, dy, x=x, y=y, x2=x2, y2=y2, c=c, burnt=burnt: (
            d.line((x + dx, y + dy, x2 + dx, y2 + dy), fill=shade(c, 0.7) if not burnt else hexrgb("#524D4A"), width=5),
            d.line((x + dx, y + dy, x2 + dx, y2 + dy), fill=c, width=3)))
    # đốm than hồng trong lõi cháy (ít)
    cnt = 0
    while cnt < 22:
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if m[int(y), int(x)] < 1.2:
            continue
        cnt += 1
        r = rnd.uniform(3, 6)
        wrap(d, lambda d, dx, dy, x=x, y=y, r=r: (d.ellipse((x + dx - r - 2, y + dy - r - 2, x + dx + r + 2, y + dy + r + 2), fill=hexrgb("#B8321A")),
                                                  d.ellipse((x + dx - r, y + dy - r, x + dx + r, y + dy + r), fill=hexrgb("#FF7A2A")),
                                                  d.ellipse((x + dx - r * .4, y + dy - r * .5, x + dx + r * .3, y + dy + r * .2), fill=hexrgb("#FFD34D"))))
    # sỏi nhỏ ngoài vết cháy
    speckle(im, rnd, 26, [hexrgb("#A89A7E"), hexrgb("#9C8F85")], 5, 9)
    return im


def ye_snow(rnd):
    img = tones("#EFE8D8", [("#E6E2D9", 0.7), ("#D8D2C4", 1.25)], 601, 160)
    m = fbm(603, 120)
    # đất lộ: viền xám bạc, lõi đất đồi đá
    layer(img, m > 1.55, hexrgb("#C7C3BA"))
    layer(img, m > 1.75, hexrgb("#A89A7E"))
    layer(img, (m > 1.75) & (fbm(604, 40) > 0.6), hexrgb("#8C8579"))
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    # vết bánh xe: 2 cặp rãnh chạy ngang, uốn sin chu kỳ S -> liền mép ngang; dọc không chạm mép
    for y0, amp, ph in ((300, 34, 0.0), (760, 26, 1.7)):
        for off in (0, 64):
            xs = np.arange(0, S + 1, 4)
            ys = y0 + off + amp * np.sin(2 * math.pi * xs / S + ph) + 10 * np.sin(4 * math.pi * xs / S + ph * 2)
            pts = list(zip(xs.tolist(), ys.tolist()))

            def f(d, dx, dy, pts=pts):
                p = [(x + dx, y + dy) for x, y in pts]
                d.line(p, fill=hexrgb("#C7C3BA"), width=20)
                d.line(p, fill=hexrgb("#A89A7E"), width=10)
                d.line([(x, y + 4) for x, y in p], fill=hexrgb("#8C8579"), width=3)
                d.line([(x, y - 11) for x, y in p], fill=hexrgb("#FFFFFF"), width=3)
            wrap(d, f)
    # dấu chân / gợn tuyết: cung bóng nhỏ
    for i in range(70):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        L = rnd.uniform(14, 30)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: (d.arc((x + dx - L, y + dy - 7, x + dx + L, y + dy + 7), 200, 340, fill=hexrgb("#D8D2C4"), width=4),
                                                  d.arc((x + dx - L, y + dy - 3, x + dx + L, y + dy + 11), 205, 335, fill=hexrgb("#FFFFFF"), width=2)))
    # đá nhỏ nhô khỏi tuyết, mũ tuyết
    for i in range(18):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S); r = rnd.uniform(7, 12)
        wrap(d, lambda d, dx, dy, x=x, y=y, r=r: (d.ellipse((x + dx - r, y + dy - r * .6, x + dx + r, y + dy + r * .6), fill=hexrgb("#6E6A62")),
                                                  d.ellipse((x + dx - r * .85, y + dy - r * .75, x + dx + r * .8, y + dy + r * .05), fill=hexrgb("#EFE8D8"))))
    # cành khô nhô lên
    tufts(im, rnd, 12, [hexrgb("#8A5A34"), hexrgb("#6E6A62")], 14)
    # lấp lánh
    for i in range(120):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        wrap(d, lambda d, dx, dy, x=x, y=y: d.rectangle((x + dx - 1, y + dy - 1, x + dx + 2, y + dy + 2), fill=hexrgb("#DCE3EA")))
    return im


def seam_ratio(a):
    a = a.astype(float)
    return (np.abs(a[:, 0] - a[:, -1]).mean() / np.abs(np.diff(a, axis=1)).mean(),
            np.abs(a[0] - a[-1]).mean() / np.abs(np.diff(a, axis=0)).mean())


if __name__ == "__main__":
    out = Path(sys.argv[1])
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([wuchao, ye_snow]):
        a = finish(fn(random.Random(505 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        print(f"terrain_{fn.__name__}: nối ngang %.2f dọc %.2f" % seam_ratio(a))
