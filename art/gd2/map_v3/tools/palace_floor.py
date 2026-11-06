"""palace_floor.py <out.png> — nền gạch vuông hoàng cung đổ nát (ô 512 liền mép, 8×8 viên 64 px).
Viên gạch xám #A39F97 / #9C8F85 / #B7AFA0, mạch #6E6A62, vài viên nứt, vài viên mất (lộ đất #A98764 + sỏi), vệt tro, cỏ dại #6AA04B ở khe."""
import random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import palette_from_style_guide, snap_to_palette
from proc_terrain import hexrgb, wrap_draw
N, SS = 512, 2; S = N * SS; rnd = random.Random(1907)
joint, cols = hexrgb("#6E6A62"), [hexrgb("#A39F97")] * 8 + [hexrgb("#9C8F85"), hexrgb("#B7AFA0")]
dirt, dirt2, ash, grass, crack = hexrgb("#A89A7E"), hexrgb("#8C8579"), hexrgb("#8C8579"), hexrgb("#6AA04B"), hexrgb("#5E6670")
im = Image.new("RGB", (S, S), joint); d = ImageDraw.Draw(im)
n, g = 8, 3 * SS; c = S // n
for r in range(n):
    for q in range(n):
        x0, y0 = q * c + g, r * c + g; x1, y1 = (q + 1) * c - g, (r + 1) * c - g
        k = rnd.random()
        if k < 0.07:   # viên mất -> đất + sỏi
            d.rectangle([x0 - g, y0 - g, x1 + g, y1 + g], fill=dirt)
            for _ in range(5):
                px, py = rnd.randint(x0, x1), rnd.randint(y0, y1); rr = rnd.randint(3, 6) * SS
                d.ellipse([px - rr, py - rr * .7, px + rr, py + rr * .7], fill=dirt2)
            continue
        col = rnd.choice(cols)
        d.rectangle([x0, y0, x1, y1], fill=col)
        d.rectangle([x0, y1 - 5 * SS, x1, y1], fill=tuple(int(v * .88) for v in col))   # bóng mép dưới (cel)
        d.rectangle([x0, y0, x1, y0 + 3 * SS], fill=tuple(min(255, int(v * 1.08)) for v in col))
        if k < 0.30:   # nứt
            x, y = rnd.randint(x0, x1), y0; pts = [(x, y)]
            while y < y1:
                x += rnd.randint(-10, 10) * SS; y += rnd.randint(8, 16) * SS; pts.append((min(max(x, x0), x1), min(y, y1)))
            d.line(pts, fill=crack, width=2 * SS)
        if k > 0.93:   # mẻ góc
            d.polygon([(x1, y0), (x1 - 22 * SS, y0), (x1, y0 + 18 * SS)], fill=dirt)
# vệt tro / bụi loang (quấn vòng)
for _ in range(7):
    cx, cy = rnd.randrange(S), rnd.randrange(S); bl = [(cx + rnd.randint(-40, 40) * SS, cy + rnd.randint(-20, 20) * SS, rnd.randint(12, 24) * SS) for _ in range(4)]
    def p(dx, dy, bl=bl):
        for bx, by, rr in bl:
            d.ellipse([bx + dx - rr, by + dy - rr * .6, bx + dx + rr, by + dy + rr * .6], fill=ash)
    wrap_draw(p, S)
# cỏ dại mọc ở mạch
for _ in range(22):
    cx, cy = rnd.randrange(n) * c, rnd.randrange(S)
    if rnd.random() < .5: cx, cy = cy, cx
    def t(dx, dy, cx=cx, cy=cy):
        for kk in (-1, 0, 1):
            d.line([cx + dx + kk * 3 * SS, cy + dy, cx + dx + kk * 6 * SS, cy + dy - (8 - abs(kk) * 2) * SS], fill=grass, width=3 * SS)
    wrap_draw(t, S)
o = np.asarray(im.resize((N, N), Image.LANCZOS))
_, pal = palette_from_style_guide(); o = snap_to_palette(o, np.full((N, N), 255), pal)
out = sys.argv[1]; Image.fromarray(o).save(out); Image.fromarray(np.tile(o, (2, 2, 1))).save(out.replace(".png", "_2x2.png"))
