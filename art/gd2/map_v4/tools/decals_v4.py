"""decals_v4.py — 12 decal 256 trong suốt cho 3 biome vùng 4 (0 credit), dùng hàm của decals_v2 (map_v2).
  tools/py tools/decals_v4.py sprites
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decals_v2 import P, blob, finish, hexrgb, light, new, scatter, shade, stalk, stone  # noqa: E402


# ---------------------------------------------------------------- Từ Châu
def xz_coins(rnd):
    """Tiền đồng Ngũ Thù rơi vãi (nhà họ Mi buôn bán): đồng tròn lỗ vuông."""
    im, d = new()
    cu = hexrgb("#C9873A")
    for x, y in scatter(rnd, 14, 70):
        r = rnd.uniform(6, 7.5)
        d.ellipse((P(x - r), P(y - r * 0.8), P(x + r), P(y + r * 0.8)), fill=cu + (255,), outline=shade(cu, 0.6) + (255,), width=K2)
        d.arc((P(x - r + 1.5), P(y - r * 0.8 + 1.5), P(x + r - 1.5), P(y + r * 0.8 - 1.5)), 190, 300, fill=light(cu, 0.4) + (255,), width=K2)
        h = 2.2
        d.rectangle((P(x - h), P(y - h * 0.8), P(x + h), P(y + h * 0.8)), fill=shade(cu, 0.45) + (255,))
    return im


def xz_vegetable_litter(rnd):
    """Rác chợ: lá rau, cọng rơm, vỏ trái cây."""
    im, d = new()
    greens = [hexrgb("#6AA04B"), hexrgb("#7DB35A"), hexrgb("#8FC266")]
    for x, y in scatter(rnd, 10, 85):
        c = rnd.choice(greens)
        blob(d, x, y, rnd.uniform(9, 14), rnd.uniform(5, 8), c, shade(c, 0.7), rot=rnd.uniform(0, 3.14), rnd=rnd)
        d.line((P(x - 6), P(y), P(x + 6), P(y)), fill=light(c, 0.35) + (255,), width=K2)
    for x, y in scatter(rnd, 22, 90):
        stalk(d, x, y, rnd.uniform(0, 6.28), rnd.uniform(12, 22), rnd.choice([hexrgb("#E0B23A"), hexrgb("#B9A27E")]), 2)
    for x, y in scatter(rnd, 4, 70):
        c = hexrgb("#E7984E")
        blob(d, x, y, 6, 4, c, shade(c, 0.7), rnd=rnd)
    return im


def xz_puddle(rnd):
    """Vũng nước mưa đọng trên đá lát."""
    im, d = new()
    w = hexrgb("#4FA3C7")
    blob(d, 128, 130, 92, 46, hexrgb("#8C8579"), rnd=rnd, n=18, jit=0.12)
    blob(d, 128, 128, 86, 41, w, shade(w, 0.75), rnd=rnd, n=18, jit=0.12)
    for _ in range(4):
        x, y, L = 128 + rnd.uniform(-50, 50), 128 + rnd.uniform(-20, 20), rnd.uniform(12, 22)
        d.arc((P(x - L), P(y - 4), P(x + L), P(y + 4)), 200, 340, fill=hexrgb("#8FD0E6") + (255,), width=K2 * 2)
    return im


def xz_broken_pots(rnd):
    """Mảnh vò sành vỡ."""
    im, d = new()
    clay = hexrgb("#A46336")
    for x, y in scatter(rnd, 12, 70):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(7, 13)
        pts = [(P(x + math.cos(a + k * 2.1 + rnd.uniform(-.3, .3)) * r), P(y + math.sin(a + k * 2.1) * r * 0.7)) for k in range(3)]
        d.polygon(pts, fill=clay + (255,), outline=shade(clay, 0.6) + (255,), width=K2)
        d.line((pts[0], pts[1]), fill=light(clay, 0.35) + (255,), width=K2)
    return im


# ---------------------------------------------------------------- Bến sông Hoài
def hb_fish_bones(rnd):
    im, d = new()
    bone = hexrgb("#E6E2D9")
    for x, y in scatter(rnd, 4, 70):
        a = rnd.uniform(-0.6, 0.6); L = rnd.uniform(36, 46)
        ca, sa = math.cos(a), math.sin(a)
        x0, y0, x1, y1 = x - ca * L / 2, y - sa * L / 2, x + ca * L / 2, y + sa * L / 2
        d.line((P(x0), P(y0), P(x1), P(y1)), fill=shade(bone, 0.65) + (255,), width=K2 * 3)
        d.line((P(x0), P(y0), P(x1), P(y1)), fill=bone + (255,), width=K2 * 2)
        for k in range(1, 6):
            t = k / 7
            bx, by = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for s in (-1, 1):
                d.line((P(bx), P(by), P(bx - ca * 4 - s * sa * 7), P(by - sa * 4 + s * ca * 7)), fill=bone + (255,), width=K2)
        # đầu cá (tam giác) ở x1, đuôi ở x0
        n = (-sa, ca)
        blob(d, x1 + ca * 6, y1 + sa * 6, 9, 7, bone, shade(bone, 0.65), rot=a, rnd=rnd, n=12, jit=0.05)
        d.ellipse((P(x1 + ca * 8 - 2), P(y1 + sa * 8 - 3), P(x1 + ca * 8 + 2), P(y1 + sa * 8 + 1)), fill=hexrgb("#2A1A12") + (255,))
        d.polygon([(P(x0), P(y0)), (P(x0 - ca * 8 + n[0] * 6), P(y0 - sa * 8 + n[1] * 6)), (P(x0 - ca * 8 - n[0] * 6), P(y0 - sa * 8 - n[1] * 6))],
                  fill=bone + (255,), outline=shade(bone, 0.65) + (255,))
    return im


def hb_footprints(rnd):
    """Dấu chân trần trên bùn (thủy tặc lên bờ)."""
    im, d = new()
    col = hexrgb("#6E6A62")
    for i in range(6):
        x = 40 + i * 35 + rnd.uniform(-3, 3)
        y = 128 + (16 if i % 2 else -16) + rnd.uniform(-3, 3)
        blob(d, x + 2, y, 13, 7, col, rnd=rnd, n=14, jit=0.06)       # bàn chân
        d.ellipse((P(x - 15), P(y - 6), P(x - 5), P(y + 6)), fill=col + (255,))  # gót
        for k in range(5):                                          # ngón (phía trước = phải)
            r = 2.6 if k == 0 else 2.0
            ty = y - 6 + k * 3
            d.ellipse((P(x + 17 - r), P(ty - r), P(x + 17 + r), P(ty + r)), fill=col + (255,))
    return im


def hb_pebbles(rnd):
    """Sỏi + vỏ trai bên mép nước."""
    im, d = new()
    for x, y in scatter(rnd, 16, 90):
        stone(d, x, y, rnd.uniform(5, 10), rnd.choice([hexrgb("#A39F97"), hexrgb("#8C8579"), hexrgb("#C6BDAB")]), rnd)
    shell = hexrgb("#EAD7BD")
    for x, y in scatter(rnd, 6, 80):
        r = rnd.uniform(6, 8)
        d.pieslice((P(x - r), P(y - r), P(x + r), P(y + r)), 180, 360, fill=shell + (255,), outline=shade(shell, 0.65) + (255,), width=K2)
        for k in (-0.5, 0, 0.5):
            d.line((P(x), P(y), P(x + k * r), P(y - r * 0.8)), fill=shade(shell, 0.75) + (255,), width=K2)
    return im


def hb_driftwood(rnd):
    """Cành củi trôi dạt + rong."""
    im, d = new()
    wood = hexrgb("#A89A7E")
    for _ in range(3):
        x, y = 128 + rnd.uniform(-50, 50), 128 + rnd.uniform(-40, 40)
        a = rnd.uniform(-0.5, 0.5); L = rnd.uniform(60, 100)
        stalk(d, x - math.cos(a) * L / 2, y - math.sin(a) * L / 2, a, L, wood, 6)
        for _ in range(2):
            t = rnd.uniform(0.2, 0.8); b = a + rnd.choice([-1, 1]) * rnd.uniform(0.5, 0.9)
            bx, by = x - math.cos(a) * L / 2 + math.cos(a) * L * t, y - math.sin(a) * L / 2 + math.sin(a) * L * t
            stalk(d, bx, by, b, rnd.uniform(14, 24), wood, 3)
    weed = hexrgb("#5E8F45")
    for x, y in scatter(rnd, 10, 70):
        stalk(d, x, y, rnd.uniform(0, 6.28), rnd.uniform(10, 18), weed, 2)
    return im


# ---------------------------------------------------------------- Núi Mang Đãng
def md_scree(rnd):
    im, d = new()
    for x, y in scatter(rnd, 26, 95):
        stone(d, x, y, rnd.uniform(4, 11), rnd.choice([hexrgb("#9C8F85"), hexrgb("#6E6A62"), hexrgb("#A39F97")]), rnd)
    return im


def md_bones(rnd):
    """Xương thú vương vãi trước hang cướp."""
    im, d = new()
    bone = hexrgb("#E6E2D9")
    for x, y in scatter(rnd, 6, 80):
        a = rnd.uniform(0, 3.14); L = rnd.uniform(22, 34)
        ca, sa = math.cos(a), math.sin(a)
        x0, y0, x1, y1 = x - ca * L / 2, y - sa * L / 2, x + ca * L / 2, y + sa * L / 2
        for (ex, ey) in ((x0, y0), (x1, y1)):
            for s in (-1, 1):
                d.ellipse((P(ex - sa * s * 3 - 4), P(ey + ca * s * 3 - 4), P(ex - sa * s * 3 + 4), P(ey + ca * s * 3 + 4)),
                          fill=bone + (255,), outline=shade(bone, 0.65) + (255,), width=K2)
        d.line((P(x0), P(y0), P(x1), P(y1)), fill=shade(bone, 0.65) + (255,), width=K2 * 6)
        d.line((P(x0), P(y0), P(x1), P(y1)), fill=bone + (255,), width=K2 * 4)
    return im


def md_ash_ring(rnd):
    """Bếp lửa tàn của cướp: vòng đá + tro + than."""
    im, d = new()
    blob(d, 128, 128, 40, 26, hexrgb("#524D4A"), rnd=rnd, n=16, jit=0.1)
    blob(d, 128, 127, 32, 20, hexrgb("#6E6A62"), rnd=rnd, n=16, jit=0.15)
    for _ in range(6):
        x, y = 128 + rnd.uniform(-22, 22), 128 + rnd.uniform(-12, 12)
        stalk(d, x, y, rnd.uniform(0, 6.28), rnd.uniform(10, 18), hexrgb("#2B2321"), 3)
    for k in range(10):
        t = 2 * math.pi * k / 10
        stone(d, 128 + math.cos(t) * 46, 128 + math.sin(t) * 31, rnd.uniform(7, 9), hexrgb("#9C8F85"), rnd)
    return im


def md_dry_grass(rnd):
    im, d = new()
    cols = [hexrgb("#B9A27E"), hexrgb("#C8A866"), hexrgb("#A89A7E")]
    for x, y in scatter(rnd, 16, 85):
        c = rnd.choice(cols)
        for _ in range(rnd.randint(4, 6)):
            stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.7, 0.7), rnd.uniform(10, 18), c, 2)
    return im


K2 = 4  # độ dày nét cơ sở (= hệ số vẽ 4x của decals_v2)
SETS = {
    "xuzhou": [("coins", xz_coins), ("vegetable_litter", xz_vegetable_litter), ("puddle", xz_puddle), ("broken_pots", xz_broken_pots)],
    "huai_bank": [("fish_bones", hb_fish_bones), ("footprints", hb_footprints), ("pebbles", hb_pebbles), ("driftwood", hb_driftwood)],
    "mangdang": [("scree", md_scree), ("bones", md_bones), ("ash_ring", md_ash_ring), ("dry_grass", md_dry_grass)],
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    for biome, fns in SETS.items():
        for i, (short, fn) in enumerate(fns):
            finish(fn(random.Random(4184 + i)), f"{biome}_{short}", out)
