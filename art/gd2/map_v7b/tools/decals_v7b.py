"""decals_v7b.py <out_dir> — 8 decal 256 trong suốt (0 credit) cho dingjun · hanzhong. Helper dlib (map_v2): vẽ 4x -> thu premult -> ép §6."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dlib import new, P, blob, stalk, finish, scatter, hexrgb, light, shade, K, stone  # noqa
from decals_v5 import arrow  # noqa

H = hexrgb


# ---------------------------------------------------------------- Định Quân Sơn
def dingjun_scree(rnd):
    im, d = new()   # đá vụn lở từ sườn núi
    for x, y in scatter(rnd, 30, 98, ell=0.6):
        stone(d, x, y, rnd.uniform(4, 12), H(rnd.choice(["#8C8579", "#9C8F85", "#6E6A62", "#A39F97"])), rnd)
    return im


def dingjun_arrows(rnd):
    im, d = new()   # tên cắm đất (Hoàng Trung bắn xuống)
    for x, y in scatter(rnd, 9, 90, ell=0.55):
        a = -math.pi / 2 + rnd.uniform(-0.5, 0.5)
        blob(d, x, y + 1, 5, 2.5, H("#5E8F45"), rnd=rnd, n=8)
        arrow(d, x, y, a + math.pi, 26, stuck=True)
    for x, y in scatter(rnd, 3, 80, ell=0.5):
        arrow(d, x, y, rnd.uniform(0, 6.28), 30)
    return im


def dingjun_moss_rocks(rnd):
    im, d = new()
    for x, y, r in [(112, 132, 24), (150, 146, 15), (86, 150, 11)]:
        stone(d, x, y, r, H("#8C8579"), rnd)
        blob(d, x - r * 0.1, y - r * 0.55, r * 0.6, r * 0.25, H("#708A40"), H("#546B34"), rnd=rnd, n=10)
    for x, y in scatter(rnd, 10, 80, ell=0.5):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.6, 0.6), rnd.uniform(8, 14), H("#6AA04B"), 2)
    return im


def dingjun_pine_needles(rnd):
    im, d = new()   # lá thông + quả thông rụng
    for x, y in scatter(rnd, 60, 96, ell=0.55):
        stalk(d, x, y, rnd.uniform(0, 6.28), rnd.uniform(8, 14), H(rnd.choice(["#316B2F", "#3E8E4E", "#A0703A"])), 1)
    for x, y in scatter(rnd, 5, 70, ell=0.5):
        blob(d, x, y, 7, 5, H("#8A5A34"), H("#5A3A22"), rnd=rnd, n=10, jit=0.05)
        for k in range(3):
            d.line((P(x - 5), P(y - 3 + k * 3), P(x + 5), P(y - 3 + k * 3)), fill=H("#5A3A22") + (255,), width=K)
    return im


# ---------------------------------------------------------------- Hán Trung
def hanzhong_cracks(rnd):
    im, d = new()   # nứt lát đá + mảnh đá vỡ
    for _ in range(4):
        x, y = 128 + rnd.uniform(-20, 20), 128 + rnd.uniform(-10, 10)
        pts = [(P(x), P(y))]
        a = rnd.uniform(0, 6.28)
        for _ in range(6):
            a += rnd.uniform(-0.6, 0.6); x += math.cos(a) * 14; y += math.sin(a) * 9
            pts.append((P(x), P(y)))
        d.line(pts, fill=H("#2B2321") + (255,), width=K * 3)
        d.line([(px + K, py + K) for px, py in pts], fill=H("#9C8F85") + (255,), width=K)
    for x, y in scatter(rnd, 7, 60, ell=0.5):
        stone(d, x, y, rnd.uniform(3, 6), H("#6E6A62"), rnd)
    return im


def hanzhong_moss(rnd):
    im, d = new()   # rêu khe đá (thành ít người qua lại)
    for x, y in scatter(rnd, 14, 80, ell=0.55):
        blob(d, x, y, rnd.uniform(8, 16), rnd.uniform(5, 9), H("#546B34"), rnd=rnd, n=12, jit=0.3)
        blob(d, x - 2, y - 2, rnd.uniform(4, 8), rnd.uniform(3, 5), H("#708A40"), rnd=rnd, n=10, jit=0.3)
    for x, y in scatter(rnd, 8, 80, ell=0.5):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.5, 0.5), 8, H("#5E8F45"), 2)
    return im


def hanzhong_chicken_bones(rnd):
    im, d = new()   # "gân gà": xương gà vứt bên bát gỗ
    blob(d, 150, 140, 22, 13, H("#8A5A34"), H("#5A3A22"), rnd=rnd, n=16, jit=0.03)
    blob(d, 150, 137, 16, 8, H("#5A3A22"), rnd=rnd, n=14, jit=0.03)
    bone = H("#E6E2D9")
    for x, y in scatter(rnd, 6, 50, 112, 136, 0.6):
        a = rnd.uniform(0, 3.14); L = rnd.uniform(12, 20)
        ca, sa = math.cos(a), math.sin(a)
        x0, y0, x1, y1 = x - ca * L / 2, y - sa * L / 2, x + ca * L / 2, y + sa * L / 2
        d.line((P(x0), P(y0), P(x1), P(y1)), fill=shade(bone, 0.65) + (255,), width=K * 5)
        d.line((P(x0), P(y0), P(x1), P(y1)), fill=bone + (255,), width=K * 3)
        for ex, ey in ((x0, y0), (x1, y1)):
            d.ellipse((P(ex - 3), P(ey - 3), P(ex + 3), P(ey + 3)), fill=bone + (255,), outline=shade(bone, 0.65) + (255,), width=K)
    return im


def hanzhong_puddle(rnd):
    im, d = new()
    blob(d, 128, 132, 84, 40, H("#524D4A"), rnd=rnd, n=22, jit=0.15)
    blob(d, 126, 128, 70, 31, H("#374C5A"), rnd=rnd, n=20, jit=0.12)
    blob(d, 112, 120, 36, 12, H("#4F6B7A"), rnd=rnd, n=14, jit=0.15)
    for cx, cy, L in [(100, 118, 18), (150, 138, 12)]:
        d.arc((P(cx - L), P(cy - 4), P(cx + L), P(cy + 4)), 200, 340, fill=H("#8FD0E6") + (255,), width=K * 2)
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for i, fn in enumerate([dingjun_scree, dingjun_arrows, dingjun_moss_rocks, dingjun_pine_needles,
                            hanzhong_cracks, hanzhong_moss, hanzhong_chicken_bones, hanzhong_puddle]):
        finish(fn(random.Random(770 + i)), fn.__name__, out)
