"""decals_v6.py <out_dir> — 12 decal 256 trong suốt (0 credit) cho xinye · bowang · changban. Helper dlib (map_v2): vẽ 4x -> thu premult -> ép §6."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dlib import new, P, blob, stalk, finish, scatter, hexrgb, light, shade, K, stone  # noqa
from decals_v5b import wuchao_ash, wuchao_scorch  # noqa

H = hexrgb


def footprint(d, x, y, rot, rnd, base="#A0703A", out="#8A5A34"):
    blob(d, x, y, 10, 5.5, H(base), H(out), rot=rot, rnd=rnd, n=12, jit=0.06)
    blob(d, x + math.cos(rot) * 3, y + math.sin(rot) * 3, 5, 2.5, shade(H(base), 0.8), rot=rot, rnd=rnd, n=8, jit=0.05)


# ---------------------------------------------------------------- Tân Dã
def xinye_straw(rnd):
    im, d = new()
    blob(d, 128, 136, 70, 30, H("#C9A35A"), H("#A87B2E"), rnd=rnd, n=18, jit=0.25)
    for x, y in scatter(rnd, 70, 90, ell=0.45):
        stalk(d, x, y, rnd.uniform(-0.6, 0.6) + (math.pi if rnd.random() < .5 else 0), rnd.uniform(12, 24), H(rnd.choice(["#E0B23A", "#E1BD6F", "#C9A35A"])), 2)
    return im


def xinye_puddle(rnd):
    im, d = new()
    blob(d, 128, 132, 86, 44, H("#A0703A"), H("#8A5A34"), rnd=rnd, n=22, jit=0.15)
    blob(d, 126, 128, 72, 34, H("#4F6B7A"), rnd=rnd, n=20, jit=0.12)
    blob(d, 112, 120, 40, 14, H("#4FA3C7"), rnd=rnd, n=14, jit=0.15)
    for cx, cy, L in [(100, 116, 20), (150, 138, 14), (132, 124, 10)]:
        d.arc((P(cx - L), P(cy - 4), P(cx + L), P(cy + 4)), 200, 340, fill=H("#8FD0E6") + (255,), width=K * 2)
    for x, y in scatter(rnd, 6, 100, ell=0.5):
        stone(d, x, y, rnd.uniform(4, 6), H("#A89A7E"), rnd)
    return im


def xinye_footprints(rnd):
    im, d = new()
    for k, (x0, y0) in enumerate([(30, 150), (40, 176)]):
        for i in range(7):
            footprint(d, x0 + i * 30, y0 - i * 6 + (6 if i % 2 else 0), -0.15, rnd)
    for i in range(6):   # vết móng lừa/lợn con băng ngang
        blob(d, 70 + i * 26, 90 + (5 if i % 2 else 0), 4, 3.5, H("#A0703A"), H("#8A5A34"), rnd=rnd, n=8)
    return im


def xinye_cobbles(rnd):
    im, d = new()
    for _ in range(9):
        x, y = rnd.uniform(60, 196), rnd.uniform(80, 176)
        w, h = rnd.uniform(26, 40), rnd.uniform(14, 20)
        d.rounded_rectangle((P(x - w / 2), P(y - h / 2 + 3), P(x + w / 2), P(y + h / 2 + 3)), P(4), fill=H("#8C8579") + (255,))
        d.rounded_rectangle((P(x - w / 2), P(y - h / 2), P(x + w / 2), P(y + h / 2)), P(4), fill=H("#B7AFA0") + (255,), outline=H("#8C8579") + (255,), width=K * 2)
        d.line((P(x - w / 2 + 4), P(y - h / 2 + 3), P(x + w / 4), P(y - h / 2 + 3)), fill=H("#D0CBC1") + (255,), width=K * 2)
    for x, y in scatter(rnd, 8, 100, ell=0.5):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.5, 0.5), 8, H("#6AA04B"), 2)
    return im


# ---------------------------------------------------------------- Bác Vọng Pha
def bowang_ash(rnd):
    return wuchao_ash(rnd)


def bowang_scorch(rnd):
    im = wuchao_scorch(rnd)
    d = __import__("PIL.ImageDraw", fromlist=["Draw"]).Draw(im)
    for x, y in scatter(rnd, 12, 96, ell=0.6):     # gốc lau cháy đen chĩa lên
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.4, 0.4), rnd.uniform(8, 14), H("#2B2321"), 2)
    return im


def bowang_fallen_reeds(rnd):
    im, d = new()
    for _ in range(26):
        x, y = rnd.uniform(50, 200), rnd.uniform(90, 170)
        a = rnd.uniform(-0.35, 0.35) + (math.pi if rnd.random() < .5 else 0)
        L = rnd.uniform(30, 52)
        burnt = rnd.random() < 0.35
        stalk(d, x, y, a, L, H("#524D4A" if burnt else "#C9A35A"), 2)
        if not burnt:
            ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
            blob(d, ex, ey, 6, 3.5, H("#EFE8D8"), H("#C7C3BA"), rot=a, rnd=rnd, n=10, jit=0.1)
    return im


def bowang_rocks(rnd):
    im, d = new()
    for x, y, r in [(110, 130, 22), (150, 142, 15), (84, 152, 11), (170, 118, 9)]:
        stone(d, x, y, r, H("#A89A7E"), rnd)
    for x, y in scatter(rnd, 16, 96, ell=0.5):
        stone(d, x, y, rnd.uniform(3, 6), H(rnd.choice(["#9C8F85", "#A89A7E"])), rnd)
    for x, y in scatter(rnd, 8, 80, ell=0.5):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.6, 0.6), rnd.uniform(10, 16), H("#C9A35A"), 2)
    return im


# ---------------------------------------------------------------- Trường Bản
def changban_footprints(rnd):
    im, d = new()   # dấu chân dân chạy loạn: nhiều hàng chéo, chen lấn
    for k in range(5):
        x0, y0 = rnd.uniform(20, 60), rnd.uniform(110, 210)
        for i in range(6):
            footprint(d, x0 + i * 28, y0 - i * 14 + (5 if i % 2 else 0), -0.45, rnd, "#A0703A", "#6B4A22")
    return im


def changban_dropped_cloth(rnd):
    im, d = new()   # mảnh vải rơi + chiếc dép cỏ + đồng xu
    blob(d, 116, 128, 54, 26, H("#3A6EA5"), H("#2A1A12"), rot=0.2, rnd=rnd, n=16, jit=0.2)
    blob(d, 108, 122, 30, 10, light(H("#3A6EA5"), 0.25), rot=0.2, rnd=rnd, n=10, jit=0.2)
    blob(d, 176, 160, 16, 7, H("#C9A35A"), H("#2A1A12"), rot=-0.4, rnd=rnd, n=12, jit=0.05)
    stalk(d, 166, 162, -0.4, 18, H("#A87B2E"), 1)
    for x, y in [(70, 166), (84, 172), (190, 112)]:
        blob(d, x, y, 5, 3.5, H("#C9873A"), H("#6B4A22"), rnd=rnd, n=10, jit=0.02)
    return im


def changban_skid(rnd):
    im, d = new()   # vết bánh xe trượt dốc (2 rãnh cong) + đất bị cày
    for off in (-18, 18):
        pts = [(P(40 + t * 176), P(150 + off - 50 * t + 20 * math.sin(t * 3))) for t in [i / 20 for i in range(21)]]
        d.line(pts, fill=H("#8A5A34") + (255,), width=K * 10)
        d.line(pts, fill=H("#A0703A") + (255,), width=K * 6)
        d.line([(x, y - K * 5) for x, y in pts], fill=H("#D8C3A0") + (255,), width=K * 2)
    for x, y in scatter(rnd, 12, 30, 200, 100, 0.6):
        blob(d, x, y, rnd.uniform(4, 7), rnd.uniform(3, 5), H("#B98A5E"), H("#8A5A34"), rnd=rnd, n=8)
    return im


def changban_pebbles(rnd):
    im, d = new()
    for x, y in scatter(rnd, 26, 98, ell=0.55):
        stone(d, x, y, rnd.uniform(3.5, 9), H(rnd.choice(["#A89A7E", "#9C8F85", "#8C8579", "#C9A66B"])), rnd)
    for x, y in scatter(rnd, 6, 80, ell=0.5):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.6, 0.6), 10, H("#708A40"), 2)
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for i, fn in enumerate([xinye_straw, xinye_puddle, xinye_footprints, xinye_cobbles,
                            bowang_ash, bowang_scorch, bowang_fallen_reeds, bowang_rocks,
                            changban_footprints, changban_dropped_cloth, changban_skid, changban_pebbles]):
        finish(fn(random.Random(660 + i)), fn.__name__, out)
