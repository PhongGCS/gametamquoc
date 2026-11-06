"""decals_v5.py — 12 decal 256 trong suốt cho 3 biome vùng 5 (0 credit), hàm decals_v2 (map_v2).
  tools/py tools/decals_v5.py sprites
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decals_v2 import P, blob, finish, hexrgb, light, new, scatter, shade, stalk, stone  # noqa: E402

K2 = 4
STEEL, WOOD = hexrgb("#9AA3AD"), hexrgb("#A0703A")


def arrow(d, x, y, a, L, fletch=hexrgb("#EFE8D8"), stuck=False):
    stalk(d, x, y, a, L, WOOD, 2)
    tx, ty = x + math.cos(a) * L, y + math.sin(a) * L
    n = (-math.sin(a), math.cos(a))
    if not stuck:
        tip = [(P(tx + math.cos(a) * 9), P(ty + math.sin(a) * 9)), (P(tx + n[0] * 4), P(ty + n[1] * 4)), (P(tx - n[0] * 4), P(ty - n[1] * 4))]
        d.polygon(tip, fill=STEEL + (255,), outline=shade(STEEL, 0.7) + (255,))
    for s in (-1, 1):
        d.line((P(x + math.cos(a) * 2), P(y + math.sin(a) * 2), P(x - math.cos(a) * 5 + n[0] * 5 * s), P(y - math.sin(a) * 5 + n[1] * 5 * s)),
               fill=fletch + (255,), width=K2 * 2)


# ---------------------------------------------------------------- doanh trại Tào (Quan Độ)
def gd_straw(rnd):
    im, d = new()
    cols = [hexrgb("#E0B23A"), hexrgb("#B9A27E"), hexrgb("#C9A35A")]
    for x, y in scatter(rnd, 60, 88):
        a = rnd.uniform(-0.5, 0.5) + (0 if rnd.random() < 0.6 else math.pi / 2)
        stalk(d, x, y, a, rnd.uniform(14, 26), rnd.choice(cols), 2)
    return im


def gd_hoofprints(rnd):
    im, d = new()
    col = hexrgb("#A87B2E")
    for i in range(7):
        x = 40 + i * 28 + rnd.uniform(-3, 3)
        y = 128 + (14 if i % 2 else -14) + rnd.uniform(-3, 3)
        d.arc((P(x - 8), P(y - 9), P(x + 8), P(y + 9)), 150, 390, fill=col + (255,), width=K2 * 4)
    return im


def gd_campfire(rnd):
    """Bếp nấu cơm của lính: vòng đá, củi cháy dở, tro, than hồng."""
    im, d = new()
    blob(d, 128, 128, 40, 26, hexrgb("#6E6A62"), rnd=rnd, n=16, jit=0.1)
    blob(d, 128, 127, 30, 18, hexrgb("#524D4A"), rnd=rnd, n=16, jit=0.15)
    for _ in range(5):
        a = rnd.uniform(0, 6.28)
        stalk(d, 128 - math.cos(a) * 14, 127 - math.sin(a) * 9, a, rnd.uniform(18, 26), hexrgb("#7A5230"), 4)
    for x, y in scatter(rnd, 7, 16, ell=0.6):
        blob(d, x, y, 3, 2.4, hexrgb("#FF7A2A"), rnd=rnd)
    for k in range(10):
        t = 2 * math.pi * k / 10
        stone(d, 128 + math.cos(t) * 46, 128 + math.sin(t) * 31, rnd.uniform(7, 9), hexrgb("#9C8F85"), rnd)
    return im


def gd_grain_spill(rnd):
    """Bao lương rách, thóc vãi ra đất."""
    im, d = new()
    sack = hexrgb("#B9A27E")
    blob(d, 108, 118, 42, 26, sack, shade(sack, 0.7), rot=-0.2, rnd=rnd, n=16, jit=0.08)
    d.line((P(80), P(110), P(130), P(102)), fill=shade(sack, 0.75) + (255,), width=K2 * 2)
    blob(d, 145, 130, 10, 7, hexrgb("#7A5230"), rnd=rnd)
    for x, y in scatter(rnd, 70, 60, 170, 140, 0.6):
        blob(d, x, y, 3, 2.2, hexrgb("#E8C547"), rnd=rnd, n=8)
    return im


# ---------------------------------------------------------------- Bạch Mã
def bm_arrows(rnd):
    """Tên cắm đất sau loạt nỏ Tiên Đăng."""
    im, d = new()
    for x, y in scatter(rnd, 11, 85):
        a = -math.pi / 2 + rnd.uniform(-0.6, 0.6)
        blob(d, x, y + 1, 4, 2, hexrgb("#A87B2E"), rnd=rnd, n=8)
        arrow(d, x - math.cos(a) * 0, y, a, rnd.uniform(22, 30), stuck=True)
    return im


def bm_shield(rnd):
    """Khiên tròn gỗ bọc da + mũ trụ rơi."""
    im, d = new()
    sh = hexrgb("#8A5A34")
    d.ellipse((P(70), P(96), P(150), P(156)), fill=sh + (255,), outline=shade(sh, 0.6) + (255,), width=K2 * 3)
    d.ellipse((P(84), P(106), P(136), P(146)), outline=hexrgb("#C9873A") + (255,), width=K2 * 3)
    d.ellipse((P(103), P(119), P(117), P(133)), fill=hexrgb("#C9873A") + (255,), outline=shade(hexrgb("#C9873A"), 0.6) + (255,), width=K2)
    hm = hexrgb("#9AA3AD")
    d.pieslice((P(150), P(112), P(196), P(160)), 180, 360, fill=hm + (255,), outline=shade(hm, 0.65) + (255,), width=K2 * 2)
    d.rectangle((P(148), P(134), P(198), P(140)), fill=shade(hm, 0.75) + (255,))
    d.line((P(173), P(112), P(173), P(102)), fill=hexrgb("#B8322A") + (255,), width=K2 * 4)
    stalk(d, 60, 170, -0.15, 70, WOOD, 2)
    return im


def bm_trampled(rnd):
    """Cỏ khô bị giẫm rạp (vệt quân đi qua)."""
    im, d = new()
    cols = [hexrgb("#C9A35A"), hexrgb("#E0B23A"), hexrgb("#A87B2E")]
    for x, y in scatter(rnd, 80, 95, ell=0.55):
        stalk(d, x, y, rnd.uniform(-0.25, 0.25) + (math.pi if rnd.random() < 0.5 else 0), rnd.uniform(14, 24), rnd.choice(cols), 2)
    return im


def bm_stones(rnd):
    im, d = new()
    for x, y in scatter(rnd, 14, 85):
        stone(d, x, y, rnd.uniform(5, 11), rnd.choice([hexrgb("#A89A7E"), hexrgb("#9C8F85"), hexrgb("#C6BDAB")]), rnd)
    for x, y in scatter(rnd, 6, 80):
        for _ in range(4):
            stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.7, 0.7), rnd.uniform(9, 15), hexrgb("#E0B23A"), 2)
    return im


# ---------------------------------------------------------------- Bến Diên Tân
def yj_cracked_mud(rnd):
    im, d = new()
    mud = hexrgb("#C9A66B")
    blob(d, 128, 128, 100, 70, mud, rnd=rnd, n=20, jit=0.1)
    crack = hexrgb("#A89A7E")
    for _ in range(10):
        x, y = 128 + rnd.uniform(-50, 50), 128 + rnd.uniform(-30, 30)
        line = [(P(x), P(y))]
        for _ in range(4):
            x += rnd.uniform(-24, 24); y += rnd.uniform(-18, 18)
            if ((x - 128) / 92) ** 2 + ((y - 128) / 64) ** 2 > 1:
                break
            line.append((P(x), P(y)))
        if len(line) > 1:
            d.line(line, fill=crack + (255,), width=K2 * 3)
    return im


def yj_rope_coil(rnd):
    """Cuộn dây chão của lái đò + mái chèo gãy."""
    im, d = new()
    rope = hexrgb("#B9A27E")
    for r in (40, 32, 24, 16):
        d.ellipse((P(110 - r), P(128 - r * 0.6), P(110 + r), P(128 + r * 0.6)), outline=shade(rope, 0.65) + (255,), width=K2 * 6)
        d.ellipse((P(110 - r), P(128 - r * 0.6), P(110 + r), P(128 + r * 0.6)), outline=rope + (255,), width=K2 * 4)
    pts = [(150, 128), (175, 135), (196, 128), (212, 140)]
    d.line([(P(x), P(y)) for x, y in pts], fill=shade(rope, 0.65) + (255,), width=K2 * 6, joint="curve")
    d.line([(P(x), P(y)) for x, y in pts], fill=rope + (255,), width=K2 * 4, joint="curve")
    return im


def yj_footprints(rnd):
    im, d = new()
    col = hexrgb("#A89A7E")
    for i in range(6):
        x = 40 + i * 35 + rnd.uniform(-3, 3)
        y = 128 + (16 if i % 2 else -16) + rnd.uniform(-3, 3)
        blob(d, x + 2, y, 13, 7, col, rnd=rnd, n=14, jit=0.06)
        d.ellipse((P(x - 15), P(y - 6), P(x - 5), P(y + 6)), fill=col + (255,))
        for k in range(5):
            r = 2.6 if k == 0 else 2.0
            ty = y - 6 + k * 3
            d.ellipse((P(x + 17 - r), P(ty - r), P(x + 17 + r), P(ty + r)), fill=col + (255,))
    return im


def yj_puddle(rnd):
    """Vũng nước Hoàng Hà vàng đục (màu đất, không xanh)."""
    im, d = new()
    blob(d, 128, 130, 94, 48, hexrgb("#A89A7E"), rnd=rnd, n=18, jit=0.12)
    blob(d, 128, 128, 86, 41, hexrgb("#C9A35A"), shade(hexrgb("#C9A35A"), 0.8), rnd=rnd, n=18, jit=0.12)
    for _ in range(4):
        x, y, L = 128 + rnd.uniform(-50, 50), 128 + rnd.uniform(-20, 20), rnd.uniform(12, 22)
        d.arc((P(x - L), P(y - 4), P(x + L), P(y + 4)), 200, 340, fill=hexrgb("#D8C3A0") + (255,), width=K2 * 2)
    return im


SETS = {
    "guandu": [("straw", gd_straw), ("hoofprints", gd_hoofprints), ("campfire", gd_campfire), ("grain_spill", gd_grain_spill)],
    "baima": [("arrows", bm_arrows), ("shield", bm_shield), ("trampled", bm_trampled), ("stones", bm_stones)],
    "yanjin": [("cracked_mud", yj_cracked_mud), ("rope_coil", yj_rope_coil), ("footprints", yj_footprints), ("puddle", yj_puddle)],
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    for biome, fns in SETS.items():
        for i, (short, fn) in enumerate(fns):
            finish(fn(random.Random(5184 + i)), f"{biome}_{short}", out)
