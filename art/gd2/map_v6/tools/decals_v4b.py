"""decals_v4b.py <out_dir> — 8 decal 256 trong suốt (0 credit) cho hapi_flood + shouchun_palace. Dùng helper decals_v2 (map_v2): vẽ 4x -> thu premult -> ép §6."""
import math
import random
import sys
from pathlib import Path

from PIL import ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dlib import new, P, blob, stalk, finish, scatter, hexrgb, light, shade, K  # noqa


def ring(d, x, y, rx, ry, col, w=2, a0=0, a1=360):
    d.arc((P(x - rx), P(y - ry), P(x + rx), P(y + ry)), a0, a1, fill=col + (255,), width=K * w)


# ---------------------------------------------------------------- Đồng Hạ Bi
def hapi_flood_ripples(rnd):
    im, d = new()
    for x, y in [(88, 96), (170, 150), (120, 186), (186, 78)]:
        for k, r in enumerate((10, 22, 36)):
            col = hexrgb("#8FD0E6") if k < 2 else hexrgb("#95B5BF")
            a0 = rnd.randint(0, 40)
            ring(d, x, y, r, r * 0.38, col, 2, 180 + a0, 360 + a0 - 20)
            ring(d, x, y, r, r * 0.38, hexrgb("#95B5BF"), 2, 20 + a0, 150 + a0)
    return im


def hapi_flood_debris(rnd):
    im, d = new()
    for x, y in scatter(rnd, 26, 92):
        a = rnd.uniform(0, math.pi)
        stalk(d, x, y, a, rnd.uniform(10, 22), rnd.choice([hexrgb("#B9A27E"), hexrgb("#C9A35A"), hexrgb("#E0B23A")]), 2)
    for x, y in scatter(rnd, 5, 80):
        a = rnd.uniform(0, math.pi)
        stalk(d, x, y, a, rnd.uniform(26, 40), hexrgb("#8A5A34"), 3)
        stalk(d, x + math.cos(a) * 14, y + math.sin(a) * 14, a + 0.7, 10, hexrgb("#8A5A34"), 2)
    for x, y in scatter(rnd, 6, 95):
        ring(d, x, y, 9, 3.5, hexrgb("#8FD0E6"), 2, 190, 350)
    return im


def hapi_flood_drowned_rice(rnd):
    im, d = new()
    for x, y in scatter(rnd, 11, 88):
        ring(d, x, y + 1, 11, 4, hexrgb("#8FD0E6"), 2, 0, 180)
        for _ in range(rnd.randint(4, 6)):
            stalk(d, x + rnd.uniform(-3, 3), y, -math.pi / 2 + rnd.uniform(-0.6, 0.6), rnd.uniform(14, 22),
                  rnd.choice([hexrgb("#829F3F"), hexrgb("#B9A27E"), hexrgb("#708A40")]), 2)
    return im


def hapi_flood_planks(rnd):
    im, d = new()
    wood = hexrgb("#8A5A34")
    for x, y, L, rot in [(100, 110, 48, 0.25), (160, 150, 40, -0.5), (90, 165, 30, 1.2)]:
        w = 9
        ca, sa = math.cos(rot), math.sin(rot)
        pts = [(x - ca * L - sa * w, y - sa * L + ca * w), (x + ca * L - sa * w, y + sa * L + ca * w),
               (x + ca * L * 0.85 + sa * w, y + sa * L * 0.85 - ca * w), (x - ca * L + sa * w, y - sa * L - ca * w)]
        d.polygon([(P(px), P(py)) for px, py in pts], fill=wood + (255,), outline=shade(wood, 0.6) + (255,), width=K * 2)
        d.line((P(x - ca * L * 0.8), P(y - sa * L * 0.8), P(x + ca * L * 0.7), P(y + sa * L * 0.7)), fill=light(wood, 0.25) + (255,), width=K * 2)
        for t in (-0.6, 0.55):
            d.ellipse((P(x + ca * L * t - 1.5), P(y + sa * L * t - 1.5), P(x + ca * L * t + 1.5), P(y + sa * L * t + 1.5)), fill=hexrgb("#5E6670") + (255,))
        ring(d, x, y + 10, L * 0.9, 5, hexrgb("#8FD0E6"), 2, 10, 170)
    return im


# ---------------------------------------------------------------- Thọ Xuân
def shouchun_palace_rug(rnd):
    im, d = new()
    red, gold = hexrgb("#B8322A"), hexrgb("#D4A537")
    x0, y0, x1, y1 = 30, 62, 226, 194
    d.rectangle((P(x0), P(y0), P(x1), P(y1)), fill=shade(red, 0.75) + (255,))
    d.rectangle((P(x0 + 2), P(y0 + 2), P(x1 - 2), P(y1 - 4)), fill=gold + (255,))
    d.rectangle((P(x0 + 8), P(y0 + 8), P(x1 - 8), P(y1 - 10)), fill=red + (255,))
    d.rectangle((P(x0 + 14), P(y0 + 14), P(x1 - 14), P(y1 - 16)), outline=gold + (255,), width=K * 2)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 3
    d.ellipse((P(cx - 26), P(cy - 20), P(cx + 26), P(cy + 20)), outline=gold + (255,), width=K * 3)
    d.ellipse((P(cx - 8), P(cy - 6), P(cx + 8), P(cy + 6)), fill=gold + (255,))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ex, ey = cx + sx * 70, cy + sy * 38
            ring(d, ex, ey, 9, 7, gold, 2, 0, 300)
    for x in range(x0 + 4, x1 - 2, 8):   # tua hai đầu
        for yy, s in ((y0, -1), (y1, 1)):
            d.line((P(x), P(yy), P(x), P(yy + s * 6)), fill=gold + (255,), width=K * 2)
    return im


def shouchun_palace_coins(rnd):
    im, d = new()
    gold = hexrgb("#E8C547")
    for x, y in scatter(rnd, 22, 90):
        d.ellipse((P(x - 7), P(y - 5), P(x + 7), P(y + 5)), fill=gold + (255,), outline=hexrgb("#A87B2E") + (255,), width=K * 2)
        d.rectangle((P(x - 2), P(y - 1.5), P(x + 2), P(y + 1.5)), fill=hexrgb("#A87B2E") + (255,))
    for x, y in [(90, 120), (160, 140)]:   # thỏi vàng nguyên bảo
        blob(d, x, y + 4, 18, 8, hexrgb("#D4A537"), hexrgb("#A87B2E"), rnd=rnd, jit=0.05)
        blob(d, x, y - 2, 9, 7, gold, hexrgb("#A87B2E"), rnd=rnd, jit=0.05)
        blob(d, x - 3, y - 4, 4, 2.5, light(gold, 0.4), rnd=rnd, jit=0.05)
    for x, y in scatter(rnd, 7, 80):      # ngọc trai
        d.ellipse((P(x - 3.5), P(y - 3.5), P(x + 3.5), P(y + 3.5)), fill=hexrgb("#F0EDE6") + (255,), outline=hexrgb("#B4B0A8") + (255,), width=K)
    return im


def shouchun_palace_petals(rnd):
    im, d = new()
    for x, y in scatter(rnd, 34, 96):
        c = rnd.choice([hexrgb("#C8553D"), hexrgb("#E5352B"), hexrgb("#F4A6B8")])
        blob(d, x, y, rnd.uniform(4, 6), rnd.uniform(2.5, 3.5), c, shade(c, 0.7), rot=rnd.uniform(0, math.pi), n=10, rnd=rnd, jit=0.1)
    return im


def shouchun_palace_wine(rnd):
    im, d = new()
    wine = hexrgb("#8A2034")
    blob(d, 140, 140, 62, 30, wine, shade(wine, 0.7), rot=0.15, n=20, rnd=rnd, jit=0.22)
    blob(d, 196, 158, 14, 7, wine, shade(wine, 0.7), rnd=rnd)
    blob(d, 120, 130, 22, 6, light(wine, 0.3), rot=0.15, rnd=rnd, jit=0.1)
    # chén rượu đồng (tước) đổ nghiêng
    br = hexrgb("#C9873A")
    blob(d, 74, 116, 24, 14, br, shade(br, 0.6), rot=-0.3, n=16, rnd=rnd, jit=0.04)
    blob(d, 92, 110, 9, 11, shade(br, 0.75), shade(br, 0.55), rot=-0.3, n=12, rnd=rnd, jit=0.04)
    blob(d, 66, 110, 12, 5, light(br, 0.35), rot=-0.3, rnd=rnd, jit=0.05)
    for lx in (52, 66):
        stalk(d, lx, 128, math.pi / 2 + 0.6, 12, br, 3)
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for i, fn in enumerate([hapi_flood_ripples, hapi_flood_debris, hapi_flood_drowned_rice, hapi_flood_planks,
                            shouchun_palace_rug, shouchun_palace_coins, shouchun_palace_petals, shouchun_palace_wine]):
        finish(fn(random.Random(4040 + i)), fn.__name__, out)
