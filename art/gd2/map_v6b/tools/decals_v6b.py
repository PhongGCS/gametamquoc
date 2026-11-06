"""decals_v6b.py — 8 decal 256 trong suốt cho 2 biome vùng 6 (0 credit), hàm decals_v2 (map_v2) + arrow của decals_v5.
  jiangling: fishing_net, planks, arrows (tên quân Tào rơi), puddle (nước xanh)
  chibi: ash, scorch, burnt_planks, chain (xích sắt gãy)
  tools/py tools/decals_v6b.py sprites
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decals_v2 import K, P, blob, finish, hexrgb, light, new, scatter, shade, stalk, stone  # noqa: E402
from decals_v5 import arrow  # noqa: E402

OUT = hexrgb("#2A1A12")


def plank(d, x, y, a, L, w, col):
    n = (-math.sin(a), math.cos(a)); c = (math.cos(a), math.sin(a))
    pts = [(x - c[0] * L / 2 + n[0] * s * w / 2, y - c[1] * L / 2 + n[1] * s * w / 2) for s in (-1, 1)]
    pts += [(x + c[0] * L / 2 + n[0] * s * w / 2, y + c[1] * L / 2 + n[1] * s * w / 2) for s in (1, -1)]
    d.polygon([(P(px), P(py)) for px, py in pts], fill=col + (255,), outline=OUT + (255,), width=K * 2)
    d.line((P(pts[0][0] + n[0] * 3), P(pts[0][1] + n[1] * 3), P(pts[3][0] + n[0] * 3), P(pts[3][1] + n[1] * 3)),
           fill=light(col, 0.25) + (255,), width=K * 2)
    d.line((P(x - c[0] * L * .3), P(y - c[1] * L * .3), P(x + c[0] * L * .1), P(y + c[1] * L * .1)), fill=shade(col, 0.7) + (255,), width=K)


# ---------------------------------------------------------------- Giang Lăng
def jl_fishing_net(rnd):
    """Lưới đánh cá phơi trên bãi: lưới ô thoi + phao gỗ + dây."""
    im, d = new()
    col = hexrgb("#B9A27E")
    cx, cy, rx, ry = 128, 128, 92, 60
    inside = lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
    for k in range(-14, 15):
        for sgn in (1, -1):
            pts = [(cx + k * 14 + sgn * t, cy + t * 0.7) for t in range(-120, 121, 4)]
            pts = [p for p in pts if inside(*p)]
            if len(pts) > 1:
                d.line([(P(x), P(y + math.sin(x * .2) * 2)) for x, y in pts], fill=shade(col, 0.75) + (255,), width=K * 2)
    pts = [(cx + rx * math.cos(t), cy + ry * math.sin(t) + rnd.uniform(-3, 3)) for t in [i * 2 * math.pi / 30 for i in range(31)]]
    d.line([(P(x), P(y)) for x, y in pts], fill=hexrgb("#8A5A34") + (255,), width=K * 3)
    for i in range(10):
        t = i * 2 * math.pi / 10
        blob(d, cx + rx * math.cos(t), cy + ry * math.sin(t), 6, 4, hexrgb("#C9873A"), OUT, rnd=rnd, n=10, jit=0.05)
    return im


def jl_planks(rnd):
    im, d = new()
    for _ in range(5):
        x, y = 128 + rnd.uniform(-60, 60), 128 + rnd.uniform(-35, 35)
        plank(d, x, y, rnd.uniform(-0.5, 0.5), rnd.uniform(70, 110), rnd.uniform(14, 18), hexrgb(rnd.choice(["#A0703A", "#8A5A34"])))
    for x, y in scatter(rnd, 5, 80):
        stone(d, x, y, rnd.uniform(5, 8), hexrgb("#9C8F85"), rnd)
    return im


def jl_arrows(rnd):
    """Tên quân Tào rơi trên bãi (mui_ten_tao): lông đen."""
    im, d = new()
    for x, y in scatter(rnd, 10, 80):
        a = rnd.uniform(-0.5, 0.5) + (math.pi if rnd.random() < 0.4 else 0)
        arrow(d, x - math.cos(a) * 25, y - math.sin(a) * 25, a, 50, fletch=hexrgb("#2B2321"))
    return im


def jl_puddle(rnd):
    """Vũng nước xanh trên bãi bến."""
    im, d = new()
    blob(d, 128, 130, 94, 48, hexrgb("#A89A7E"), rnd=rnd, n=18, jit=0.12)
    blob(d, 128, 128, 86, 41, hexrgb("#4FA3C7"), shade(hexrgb("#4FA3C7"), 0.8), rnd=rnd, n=18, jit=0.12)
    for _ in range(4):
        x, y, L = 128 + rnd.uniform(-50, 50), 128 + rnd.uniform(-20, 20), rnd.uniform(12, 22)
        d.arc((P(x - L), P(y - 4), P(x + L), P(y + 4)), 200, 340, fill=hexrgb("#8FD0E6") + (255,), width=K * 2)
    return im


# ---------------------------------------------------------------- Xích Bích
def cb_ash(rnd):
    im, d = new()
    blob(d, 128, 130, 96, 52, hexrgb("#9C8F85"), rnd=rnd, n=20, jit=0.2)
    blob(d, 124, 128, 70, 36, hexrgb("#6E6A62"), rnd=rnd, n=18, jit=0.25)
    for x, y in scatter(rnd, 30, 70):
        blob(d, x, y, rnd.uniform(3, 7), rnd.uniform(2, 4), hexrgb(rnd.choice(["#524D4A", "#C7C3BA"])), rnd=rnd, n=8)
    return im


def cb_scorch(rnd):
    """Vết cháy xém có than hồng."""
    im, d = new()
    for k in range(14):
        a = k * 2 * math.pi / 14 + rnd.uniform(-0.1, 0.1); L = rnd.uniform(70, 100)
        d.polygon([(P(128 + math.cos(a - 0.18) * 30), P(128 + math.sin(a - 0.18) * 20)),
                   (P(128 + math.cos(a) * L), P(128 + math.sin(a) * L * 0.6)),
                   (P(128 + math.cos(a + 0.18) * 30), P(128 + math.sin(a + 0.18) * 20))], fill=hexrgb("#2B2321") + (255,))
    blob(d, 128, 128, 52, 32, hexrgb("#2B2321"), rnd=rnd, n=18)
    blob(d, 128, 128, 36, 22, hexrgb("#524D4A"), rnd=rnd, n=16, jit=0.25)
    for x, y in scatter(rnd, 9, 30, ell=0.6):
        blob(d, x, y, 4, 3, hexrgb("#FF7A2A"), rnd=rnd, n=8)
        blob(d, x - 1, y - 1, 1.8, 1.4, hexrgb("#FFD34D"), rnd=rnd, n=6)
    return im


def cb_burnt_planks(rnd):
    im, d = new()
    for _ in range(5):
        x, y = 128 + rnd.uniform(-70, 70), 128 + rnd.uniform(-40, 40)
        plank(d, x, y, rnd.uniform(-0.7, 0.7), rnd.uniform(60, 100), rnd.uniform(13, 17), hexrgb(rnd.choice(["#524D4A", "#2B2321", "#6B3A22"])))
    for x, y in scatter(rnd, 6, 70):
        blob(d, x, y, 3, 2.5, hexrgb("#FF7A2A"), rnd=rnd, n=8)
    return im


def cb_chain(rnd):
    """Đoạn xích sắt gãy nằm lăn lóc (xích liên hoàn bị chặt)."""
    im, d = new()
    steel, dk = hexrgb("#9AA3AD"), hexrgb("#5E6670")
    x, y, a = 30, 128, 0.0
    for i in range(11):
        a = max(-0.45, min(0.45, a + rnd.uniform(-0.3, 0.3)))
        x += math.cos(a) * 17; y += math.sin(a) * 17
        if i % 2 == 0:   # mắt xích nằm phẳng: vòng dày
            box = (P(x - 15), P(y - 9), P(x + 15), P(y + 9))
            d.ellipse(box, fill=OUT + (255,))
            d.ellipse((P(x - 13), P(y - 7), P(x + 13), P(y + 7)), fill=steel + (255,))
            d.ellipse((P(x - 7), P(y - 2.5), P(x + 7), P(y + 2.5)), fill=dk + (255,))
            d.arc((P(x - 12), P(y - 6), P(x + 12), P(y + 6)), 190, 290, fill=hexrgb("#DCE3EA") + (255,), width=K * 2)
        else:            # mắt xích đứng: thanh dọc theo hướng
            c = (math.cos(a) * 11, math.sin(a) * 11)
            d.line((P(x - c[0]), P(y - c[1]), P(x + c[0]), P(y + c[1])), fill=OUT + (255,), width=K * 8)
            d.line((P(x - c[0]), P(y - c[1]), P(x + c[0]), P(y + c[1])), fill=dk + (255,), width=K * 5)
    for x2, y2 in scatter(rnd, 5, 70):
        stone(d, x2, y2, rnd.uniform(4, 7), hexrgb("#6E6A62"), rnd)
    return im


SETS = {
    "jiangling": [("fishing_net", jl_fishing_net), ("planks", jl_planks), ("arrows", jl_arrows), ("puddle", jl_puddle)],
    "chibi": [("ash", cb_ash), ("scorch", cb_scorch), ("burnt_planks", cb_burnt_planks), ("chain", cb_chain)],
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    for biome, fns in SETS.items():
        for i, (short, fn) in enumerate(fns):
            finish(fn(random.Random(6206 + i)), f"{biome}_{short}", out)
