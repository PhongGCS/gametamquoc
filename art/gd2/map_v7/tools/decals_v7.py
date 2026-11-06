"""decals_v7.py <out_dir> — 12 decal 256 trong suốt (0 credit) cho jiameng · luofeng · bashu. Helper dlib/decals_v5 (map_v2/v5): vẽ 4x -> thu premult -> ép §6."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dlib import new, P, blob, stalk, finish, scatter, hexrgb, light, shade, K, stone  # noqa
from decals_v5 import gd_hoofprints, gd_campfire, arrow  # noqa

H = hexrgb


# ---------------------------------------------------------------- Gia Manh Quan (đèo)
def jiameng_hoofprints(rnd):
    return gd_hoofprints(rnd)


def jiameng_campfire(rnd):
    return gd_campfire(rnd)


def jiameng_gravel(rnd):
    im, d = new()
    for x, y in scatter(rnd, 30, 98, ell=0.55):
        stone(d, x, y, rnd.uniform(3.5, 9), H(rnd.choice(["#B4B0A8", "#A39F97", "#8C8579", "#B7AFA0"])), rnd)
    for x, y in scatter(rnd, 6, 80, ell=0.5):
        for _ in range(3):
            stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.7, 0.7), rnd.uniform(8, 13), H("#C9A35A"), 2)
    return im


def jiameng_cracks(rnd):
    """Nền đá nứt: phiến đá phẳng lớn với khe nứt + cỏ khe."""
    im, d = new()
    blob(d, 128, 130, 92, 46, H("#A39F97"), H("#6E6A62"), rnd=rnd, n=12, jit=0.12)
    blob(d, 112, 118, 60, 22, H("#B4B0A8"), rnd=rnd, n=10, jit=0.15)
    for _ in range(3):
        x, y, a = rnd.uniform(70, 180), rnd.uniform(110, 150), rnd.uniform(-0.5, 0.5)
        pts = [(x, y)]
        for _ in range(4):
            a += rnd.uniform(-0.6, 0.6); x += math.cos(a) * 14; y += math.sin(a) * 6; pts.append((x, y))
        d.line([(P(px), P(py)) for px, py in pts], fill=H("#524D4A") + (255,), width=K * 2)
    for x, y in scatter(rnd, 7, 70, ell=0.4):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.5, 0.5), 9, H("#708A40"), 2)
    return im


# ---------------------------------------------------------------- Lạc Phượng Pha
def luofeng_arrows(rnd):
    """Tên phục binh Trương Nhiệm cắm dày trên dốc (lông trắng + vài lông xám)."""
    im, d = new()
    for x, y in scatter(rnd, 15, 92):
        a = -math.pi / 2 + 0.5 + rnd.uniform(-0.35, 0.35)      # cùng một hướng bắn từ trên dốc
        blob(d, x, y + 1, 4, 2, H("#5A3A22"), rnd=rnd, n=8)
        arrow(d, x, y, a, rnd.uniform(20, 30), fletch=H(rnd.choice(["#EFE8D8", "#EFE8D8", "#C7C3BA"])), stuck=True)
    for x, y in scatter(rnd, 3, 80):          # vài mũi gãy nằm
        stalk(d, x, y, rnd.uniform(0, 6.28), rnd.uniform(12, 18), H("#A0703A"), 2)
    return im


def luofeng_leaves(rnd):
    """Đống lá khô rụng trên dốc."""
    im, d = new()
    blob(d, 128, 132, 76, 32, H("#7A5230"), rnd=rnd, n=18, jit=0.25)
    for x, y in scatter(rnd, 60, 86, ell=0.42):
        c = H(rnd.choice(["#A87B2E", "#C9962A", "#8A5A34", "#708A40", "#E0B23A"]))
        blob(d, x, y, rnd.uniform(5, 8), rnd.uniform(2.5, 4), c, shade(c, 0.65), rot=rnd.uniform(0, 3.14), rnd=rnd, n=8, jit=0.1)
    return im


def luofeng_roots(rnd):
    """Rễ cây trồi khỏi đất dốc."""
    im, d = new()
    blob(d, 128, 136, 70, 22, H("#7A5230"), rnd=rnd, n=14, jit=0.25)
    for k in range(6):
        x, y, a = 128 + rnd.uniform(-12, 12), 126, (k / 5) * math.pi * 0.9 + 0.15
        a = math.pi - a if k % 2 else a
        pts = [(x, y)]
        for _ in range(5):
            a += rnd.uniform(-0.35, 0.35); x += math.cos(a) * 16; y += math.sin(a) * 7 + 2; pts.append((x, y))
        pp = [(P(px), P(py)) for px, py in pts]
        d.line(pp, fill=H("#5A3A22") + (255,), width=K * 8)
        d.line(pp, fill=H("#8A5A34") + (255,), width=K * 5)
        d.line([(px, py - K * 2) for px, py in pp], fill=H("#A0703A") + (255,), width=K * 2)
    for x, y in scatter(rnd, 6, 80, ell=0.5):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.6, 0.6), 10, H("#6AA04B"), 2)
    return im


def luofeng_stones(rnd):
    im, d = new()
    for x, y, r in [(118, 128, 20), (152, 140, 13), (92, 146, 10)]:
        stone(d, x, y, r, H("#9C8F85"), rnd)
        blob(d, x - r * 0.2, y - r * 0.45, r * 0.6, r * 0.22, H("#6AA04B"), rnd=rnd, n=10)
    for x, y in scatter(rnd, 14, 90, ell=0.5):
        stone(d, x, y, rnd.uniform(3, 6), H(rnd.choice(["#8C8579", "#A89A7E"])), rnd)
    return im


# ---------------------------------------------------------------- Rừng Ba Thục
def bashu_moss(rnd):
    """Mảng rêu dày sáng với chồi nhỏ."""
    im, d = new()
    blob(d, 128, 130, 82, 38, H("#3E8E4E"), H("#236830"), rnd=rnd, n=20, jit=0.22)
    blob(d, 116, 124, 54, 22, H("#5E8F45"), rnd=rnd, n=16, jit=0.25)
    for x, y in scatter(rnd, 40, 70, ell=0.42):
        blob(d, x, y, 3.5, 2.5, H(rnd.choice(["#7DB35A", "#6AA04B", "#8FC266"])), rnd=rnd, n=8)
    return im


def bashu_mushrooms(rnd):
    """Cụm nấm rừng trên gốc mục."""
    im, d = new()
    blob(d, 128, 140, 50, 18, H("#6B4A22"), H("#5A3A22"), rnd=rnd, n=14, jit=0.2)
    for x, y, r, c in [(108, 130, 13, "#C8553D"), (134, 124, 16, "#C8553D"), (158, 136, 10, "#E1BD6F"), (90, 142, 8, "#E1BD6F"), (146, 146, 7, "#C8553D")]:
        d.rectangle((P(x - r * 0.25), P(y), P(x + r * 0.25), P(y + r * 0.9)), fill=H("#EFE8D8") + (255,), outline=H("#9C8F85") + (255,), width=K)
        d.pieslice((P(x - r), P(y - r * 0.8), P(x + r), P(y + r * 0.6)), 180, 360, fill=H(c) + (255,), outline=shade(H(c), 0.6) + (255,), width=K * 2)
        for k in range(3):
            dx = (k - 1) * r * 0.45
            d.ellipse((P(x + dx - 1.6), P(y - r * 0.45 - 1.6), P(x + dx + 1.6), P(y - r * 0.45 + 1.6)), fill=H("#F5F0E6") + (255,))
    for x, y in scatter(rnd, 8, 80, ell=0.4):
        stalk(d, x, y, -math.pi / 2 + rnd.uniform(-0.6, 0.6), 10, H("#54A638"), 2)
    return im


def bashu_branch(rnd):
    """Cành cây mục đổ phủ rêu."""
    im, d = new()
    pts = [(40, 150), (90, 138), (140, 130), (190, 120), (216, 112)]
    pp = [(P(x), P(y)) for x, y in pts]
    d.line(pp, fill=H("#3B2A1A" if False else "#5A3A22") + (255,), width=K * 16)
    d.line(pp, fill=H("#6B4A22") + (255,), width=K * 11)
    d.line([(x, y - K * 3) for x, y in pp], fill=H("#5E8F45") + (255,), width=K * 5)
    for (x, y), a, L in [((110, 134), -1.0, 34), ((160, 126), 0.9, 26), ((70, 144), 1.2, 22)]:
        stalk(d, x, y, a, L, H("#6B4A22"), 4)
    for x, y in scatter(rnd, 12, 70, 128, 132, 0.25):
        blob(d, x, y, 4, 2.5, H(rnd.choice(["#7DB35A", "#6AA04B"])), rnd=rnd, n=8)
    return im


def bashu_puddle(rnd):
    """Vũng nước suối đọng giữa đá rêu."""
    im, d = new()
    blob(d, 128, 132, 78, 38, H("#5A3A22"), rnd=rnd, n=20, jit=0.15)
    blob(d, 126, 128, 66, 30, H("#2C677C"), rnd=rnd, n=20, jit=0.12)
    blob(d, 114, 122, 36, 12, H("#4FA3C7"), rnd=rnd, n=14, jit=0.15)
    for cx, cy, L in [(100, 118, 18), (148, 136, 12)]:
        d.arc((P(cx - L), P(cy - 4), P(cx + L), P(cy + 4)), 200, 340, fill=H("#8FD0E6") + (255,), width=K * 2)
    for k in range(9):
        t = 2 * math.pi * k / 9
        x, y = 128 + math.cos(t) * 74, 132 + math.sin(t) * 36
        stone(d, x, y, rnd.uniform(6, 10), H("#6E6A62"), rnd)
        blob(d, x - 1, y - 4, 5, 2.5, H("#5E8F45"), rnd=rnd, n=8)
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for i, fn in enumerate([jiameng_hoofprints, jiameng_campfire, jiameng_gravel, jiameng_cracks,
                            luofeng_arrows, luofeng_leaves, luofeng_roots, luofeng_stones,
                            bashu_moss, bashu_mushrooms, bashu_branch, bashu_puddle]):
        finish(fn(random.Random(770 + i)), fn.__name__, out)
