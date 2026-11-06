"""anim_v6b.py — prop động Xích Bích (0 credit), dựa anim_v5b (map_v5b): lửa 5 lớp CÓ VIỀN TỐI #2A1A12, vẽ @2x rồi finish_cell (§6).
  prop_chibi_chained_ships_burning(_anim)  3 thuyền xích liền nhau đang cháy, ô 512, 6 frame: nền = prop_chibi_chained_ships@2x (nano) + ám muội, lửa 3 cụm lớn + 4 cụm nhỏ.
  prop_chibi_fire_boat_burning(_anim)      hỏa thuyền cỏ đang cháy, ô 256, 6 frame: nền = prop_chibi_fire_boat@2x (nano).
  prop_chibi_smoke(_anim)                  khói đen 2 cột Xích Bích, ô 256, 8 frame, viền tối, trôi lên lặp liền.
  tools/py tools/anim_v6b.py [tên...]"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anim_v5b import OUTL, fire_group, save, spark  # noqa: E402
from proc_terrain import hexrgb  # noqa: E402


def soot(a, rnd, n, box):
    """Ám muội: tối loang mềm trên phần vật (alpha>0)."""
    x0, y0, x1, y1 = box
    m = Image.new("L", (a.shape[1], a.shape[0]), 0); d = ImageDraw.Draw(m)
    for _ in range(n):
        cx, cy = rnd.randint(x0, x1), rnd.randint(y0, y1); r = rnd.randint(30, 70)
        d.ellipse([cx - r, cy - r * .8, cx + r, cy + r * .8], fill=rnd.randint(120, 190))
    k = np.asarray(m.filter(ImageFilter.GaussianBlur(14))).astype(float)[..., None] / 255
    out = a.copy().astype(float)
    out[..., :3] = out[..., :3] * (1 - .55 * k) + np.array(hexrgb("#2B2321")) * .55 * k
    return out.clip(0, 255).astype(np.uint8)


def burn(src, name, cell, groups_fn, sparks, soot_n):
    base = np.asarray(Image.open(src).convert("RGBA"))
    C = base.shape[0]
    ys, xs = np.nonzero(base[..., 3] > 128)
    x0, x1, top, bot = xs.min(), xs.max(), ys.min(), ys.max()
    base = soot(base, random.Random(7), soot_n, (x0, top + (bot - top) // 3, x1, bot))
    groups = groups_fn(x0, x1, top, bot)
    frames = []
    for f in range(6):
        ph = 2 * math.pi * f / 6
        im = Image.fromarray(base.copy())
        lay = Image.new("RGBA", (C, C), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for gx, gy, sc, tg in groups:
            fire_group(d, gx, gy, sc, tg, ph + gx * 0.01)
        for i, (sx, sy) in enumerate(sparks(x0, x1, top, bot)):
            t = ((f / 6) + i / 5) % 1
            if t > 0.75:
                continue
            spark(d, sx + 40 * math.sin(i * 2.3 + t * 3), sy - 20 - t * 60, 7 * (1 - t) + 4,
                  ["#FFF1B0", "#FFD34D", "#FF7A2A", "#FFD34D", "#FFF1B0"][i % 5])
        im.alpha_composite(lay)
        frames.append(np.asarray(im))
    save(name, frames, cell)


BIG = [(-34, 22, 80, 0.0), (-10, 28, 120, 1.3), (16, 26, 140, 2.6), (40, 20, 86, 4.0)]
MID = [(-20, 20, 80, 0.7), (4, 24, 120, 2.0), (26, 18, 70, 3.4)]


def chained_ships_burning():
    def groups(x0, x1, top, bot):
        W, H = x1 - x0, bot - top
        g = []
        for k, fx in enumerate((0.17, 0.5, 0.84)):          # 3 cụm lớn trên boong/lầu mỗi thuyền
            g.append((x0 + W * fx, top + H * 0.55, 1.25, BIG))
        for k, fx in enumerate((0.06, 0.32, 0.66, 0.95)):   # 4 cụm nhỏ: mũi/đuôi + cầu ván giữa
            g.append((x0 + W * fx, top + H * 0.7, 0.75, MID))
        return g
    sp = lambda x0, x1, top, bot: [(x0 + (x1 - x0) * f, top + 60) for f in (0.12, 0.3, 0.5, 0.7, 0.88)]
    burn("sprites/prop_chibi_chained_ships@2x.png", "prop_chibi_chained_ships_burning", 512, groups, sp, 22)


def fire_boat_burning():
    def groups(x0, x1, top, bot):
        W, H = x1 - x0, bot - top
        return [(x0 + W * 0.5, top + H * 0.45, 1.0, BIG), (x0 + W * 0.22, top + H * 0.6, 0.7, MID), (x0 + W * 0.78, top + H * 0.6, 0.7, MID)]
    sp = lambda x0, x1, top, bot: [((x0 + x1) / 2, top + 10)] * 5
    burn("sprites/prop_chibi_fire_boat@2x.png", "prop_chibi_fire_boat_burning", 256, groups, sp, 8)


def smoke():
    """Khói đen Xích Bích: 2 cột lệch pha, nghiêng theo gió Đông (trôi sang trái), viền tối."""
    C, B, N, puffs = 512, 492, 8, 9
    frames = []
    for f in range(N):
        im = Image.new("RGBA", (C, C), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        items = []
        for col, (bx, ph0) in enumerate(((C // 2 + 50, 0.0), (C // 2 - 40, 0.5))):
            for i in range(puffs):
                t = ((f / N) + i / puffs + ph0 / puffs) % 1
                y = B - 30 - t * 380
                x = bx + 30 * math.sin(t * 4 + i + col) - t * 90
                r = (30 + 46 * math.sin(min(t, .85) / .85 * math.pi * .5)) * (1 - max(0, t - .7) / .3 * .8)
                items.append((t, x, y, r))
        srt = sorted(items, key=lambda q: -q[0])
        for t, x, y, r in srt:
            d.ellipse([x - r - 6, y - r * .8 - 6, x + r + 6, y + r * .8 + 6], fill=OUTL)
        for t, x, y, r in srt:
            dark = t < 0.5
            d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=hexrgb("#2B2321" if dark else "#524D4A"))
            d.ellipse([x - r * .75, y - r * .8 + 3, x + r * .45, y + r * .25], fill=hexrgb("#524D4A" if dark else "#6E6A62"))
            d.ellipse([x - r * .55, y - r * .7 + 3, x - r * .05, y - r * .2], fill=hexrgb("#6E6A62" if dark else "#9C8F85"))
            if t < 0.18:  # đáy cột ánh lửa
                d.ellipse([x - r * .4, y + r * .1, x + r * .3, y + r * .6], fill=hexrgb("#B8321A"))
        frames.append(np.asarray(im))
    save("prop_chibi_smoke", frames, 256)


if __name__ == "__main__":
    for fn in sys.argv[1:] or ["chained_ships_burning", "fire_boat_burning", "smoke"]:
        globals()[fn]()
