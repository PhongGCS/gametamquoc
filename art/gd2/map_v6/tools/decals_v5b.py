"""decals_v5b.py <out_dir> — 8 decal 256 trong suốt (0 credit) cho wuchao + ye_snow. Helper dlib (decals_v2 của map_v2): vẽ 4x -> thu premult -> ép §6."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dlib import new, P, blob, stalk, finish, scatter, hexrgb, light, shade, K  # noqa

H = hexrgb


def grain(d, x, y, rnd, cols=("#E0B23A", "#F3DFA8", "#E0B23A")):
    c = H(rnd.choice(cols)); a = rnd.uniform(0, math.pi)
    blob(d, x, y, 3.2, 2.0, c, shade(c, 0.7), rot=a, n=8, rnd=rnd, jit=0.05)


# ---------------------------------------------------------------- Ô Sào
def wuchao_ash(rnd):
    im, d = new()
    blob(d, 128, 130, 92, 62, H("#9C8F85"), H("#6E6A62"), rnd=rnd, n=22, jit=0.22)
    blob(d, 120, 126, 66, 42, H("#6E6A62"), rnd=rnd, n=18, jit=0.25)
    blob(d, 136, 132, 34, 20, H("#524D4A"), rnd=rnd, n=14, jit=0.3)
    for x, y in scatter(rnd, 16, 70, ell=0.6):
        blob(d, x, y, rnd.uniform(4, 8), rnd.uniform(3, 5), H(rnd.choice(["#C7C3BA", "#9C8F85", "#524D4A"])), rnd=rnd, n=8)
    for x, y in scatter(rnd, 7, 40, ell=0.5):
        stalk(d, x, y, rnd.uniform(0, math.pi), rnd.uniform(10, 18), H("#2B2321"), 3)
    return im


def wuchao_grain(rnd):
    im, d = new()
    for cx, cy, r, n in [(110, 120, 46, 70), (168, 150, 32, 40), (80, 170, 22, 18)]:
        blob(d, cx, cy, r * 0.55, r * 0.32, H("#C9A35A"), H("#A87B2E"), rnd=rnd, n=14)
        for x, y in scatter(rnd, n, r, cx, cy, 0.6):
            grain(d, x, y, rnd)
    for x, y in scatter(rnd, 10, 95):
        stalk(d, x, y, rnd.uniform(0, math.pi), rnd.uniform(10, 18), H("#C9A35A"), 2)
    return im


def wuchao_scorch(rnd):
    im, d = new()
    # vết cháy hình sao tia: rìa xém nâu -> than -> lõi đen + than hồng
    pts = []
    for i in range(28):
        t = 2 * math.pi * i / 28
        r = (100 if i % 2 else 64) * rnd.uniform(0.75, 1.0)
        pts.append((P(128 + math.cos(t) * r), P(128 + math.sin(t) * r * 0.72)))
    d.polygon(pts, fill=H("#6B4A22") + (255,))
    blob(d, 128, 128, 72, 50, H("#524D4A"), rnd=rnd, n=20, jit=0.25)
    blob(d, 126, 126, 46, 30, H("#2B2321"), rnd=rnd, n=16, jit=0.25)
    for x, y in scatter(rnd, 9, 34, ell=0.6):
        r = rnd.uniform(3, 5)
        blob(d, x, y, r + 1.5, r + 1.5, H("#B8321A"), rnd=rnd, n=10, jit=0.1)
        blob(d, x, y, r, r, H("#FF7A2A"), rnd=rnd, n=10, jit=0.1)
        blob(d, x - 1, y - 1, r * 0.4, r * 0.4, H("#FFD34D"), rnd=rnd, n=8, jit=0.1)
    return im


def wuchao_torn_sack(rnd):
    im, d = new()
    sack = H("#B9A27E")
    # bao nằm ngang, miệng rách bên phải
    blob(d, 100, 120, 62, 34, sack, H("#2A1A12"), rot=-0.12, rnd=rnd, n=20, jit=0.06)
    blob(d, 88, 108, 36, 12, light(sack, 0.25), rot=-0.12, rnd=rnd, n=12, jit=0.08)
    for i in range(5):                                     # vết khâu
        x = 62 + i * 14
        d.line((P(x), P(98 + i * -1.6), P(x + 4), P(140 - i * 1.6)), fill=shade(sack, 0.7) + (255,), width=K * 2)
    # mép rách răng cưa
    teeth = [(158, 96), (150, 104), (162, 112), (151, 120), (163, 130), (150, 138), (158, 146)]
    d.polygon([(P(x), P(y)) for x, y in [(140, 92)] + teeth + [(140, 150)]], fill=shade(sack, 0.7) + (255,), outline=H("#2A1A12") + (255,), width=K * 2)
    # hạt tràn ra
    for x, y in scatter(rnd, 90, 42, 190, 140, 0.55):
        grain(d, x, y, rnd)
    for x, y in scatter(rnd, 30, 26, 168, 124, 0.7):
        grain(d, x, y, rnd)
    return im


# ---------------------------------------------------------------- Nghiệp tuyết
def ye_snow_drift(rnd):
    im, d = new()
    for cx, cy, rx, ry in [(110, 140, 78, 34), (172, 120, 48, 24), (70, 116, 30, 16)]:
        blob(d, cx, cy + 4, rx, ry, H("#C7C3BA"), H("#9C8F85"), rnd=rnd, n=20, jit=0.08)
        blob(d, cx - 2, cy - 2, rx * 0.95, ry * 0.85, H("#EFE8D8"), rnd=rnd, n=20, jit=0.08)
        blob(d, cx - rx * 0.25, cy - ry * 0.35, rx * 0.45, ry * 0.3, H("#FFFFFF"), rnd=rnd, n=14, jit=0.1)
    for x, y in scatter(rnd, 10, 90, ell=0.5):
        d.rectangle((P(x), P(y), P(x + 2), P(y + 2)), fill=H("#DCE3EA") + (255,))
    return im


def ye_snow_footprints(rnd):
    im, d = new()
    # 2 hàng dấu ủng chéo màn hình
    for k, (x0, y0) in enumerate([(40, 200), (70, 214)]):
        for i in range(6):
            x, y = x0 + i * 30 + (8 if i % 2 else 0), y0 - i * 26 - (8 if i % 2 else 0)
            blob(d, x, y, 13, 7.5, H("#C7C3BA"), H("#8C8579"), rot=-0.75, rnd=rnd, n=12, jit=0.06)
            blob(d, x - 1, y + 1, 9, 4.5, H("#A89A7E"), rot=-0.75, rnd=rnd, n=10, jit=0.06)
    for x, y in scatter(rnd, 8, 95, ell=0.5):
        d.rectangle((P(x), P(y), P(x + 2), P(y + 2)), fill=H("#DCE3EA") + (255,))
    return im


def ye_snow_ice(rnd):
    im, d = new()
    blob(d, 128, 128, 88, 52, H("#C7C3BA"), H("#5E6670"), rnd=rnd, n=22, jit=0.12)
    blob(d, 128, 126, 80, 46, H("#9AA3AD"), rnd=rnd, n=22, jit=0.1)
    blob(d, 120, 120, 64, 34, H("#DCE3EA"), rnd=rnd, n=18, jit=0.12)
    for (a, b) in [((96, 112), (140, 132)), ((140, 132), (176, 118)), ((140, 132), (150, 156)), ((118, 122), (108, 146))]:
        d.line((P(a[0]), P(a[1]), P(b[0]), P(b[1])), fill=H("#5E6670") + (255,), width=K * 2)
    blob(d, 98, 108, 16, 5, H("#FFFFFF"), rot=-0.3, rnd=rnd, n=10, jit=0.05)
    blob(d, 150, 140, 8, 3, H("#FFFFFF"), rot=-0.3, rnd=rnd, n=8, jit=0.05)
    return im


def ye_snow_pine_twigs(rnd):
    im, d = new()
    for cx, cy, a in [(100, 120, -0.3), (160, 156, 0.4), (84, 172, 2.6)]:
        L = 60
        x2, y2 = cx + math.cos(a) * L, cy + math.sin(a) * L
        stalk(d, cx, cy, a, L, H("#6B3A22"), 3)
        for t in [0.2, 0.4, 0.6, 0.8]:
            px, py = cx + math.cos(a) * L * t, cy + math.sin(a) * L * t
            for s in (-1, 1):
                stalk(d, px, py, a + s * 0.8, 20 * (1.1 - t * 0.5), H("#5E8F45"), 4)
        blob(d, (cx + x2) / 2, (cy + y2) / 2 - 4, 20, 7, H("#EFE8D8"), H("#C7C3BA"), rot=a, rnd=rnd, n=12, jit=0.15)
    for x, y in scatter(rnd, 6, 90, ell=0.5):
        blob(d, x, y, 4, 3, H("#8A5A34"), H("#2A1A12"), rnd=rnd, n=8)       # quả thông nhỏ
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for i, fn in enumerate([wuchao_ash, wuchao_grain, wuchao_scorch, wuchao_torn_sack,
                            ye_snow_drift, ye_snow_footprints, ye_snow_ice, ye_snow_pine_twigs]):
        finish(fn(random.Random(550 + i)), fn.__name__, out)
