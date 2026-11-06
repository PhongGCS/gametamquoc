"""
gd2/map_v2/work/decals_v2.py — decal 256×256 nền trong suốt cho 5 biome vùng 2, vẽ bằng thuật toán (0 credit).
Vẽ ở 4x -> thu 256 (premult) -> mép sắc -> ép bảng §6. Viền mảnh màu tối của chính vật liệu (STYLE §4), không đế đất.
Tỉ lệ cố định như GĐ1 (sỏi < đầu người 38 px), nội dung trong khung ~216 px giữa ô.

  uv run --python 3.12 --with pillow --with numpy --with scipy python work/decals_v2.py <out_dir>
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ART = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide, resize_premult, sharpen_alpha, snap_to_palette  # noqa: E402
from proc_terrain import hexrgb, light, shade  # noqa: E402

C, K = 256, 4
S = C * K
PAL = palette_from_style_guide()[1]
FONT = str(ART / "ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf")  # OFL (AD: không dùng font hệ thống)


def new():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def P(v):
    return v * K


def blob(d, x, y, rx, ry, col, out=None, rot=0, n=14, rnd=None, jit=0.18):
    rnd = rnd or random
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = 1 + rnd.uniform(-jit, jit)
        px, py = math.cos(t) * rx * r, math.sin(t) * ry * r
        pts.append((P(x + px * math.cos(rot) - py * math.sin(rot)), P(y + px * math.sin(rot) + py * math.cos(rot))))
    d.polygon(pts, fill=col + (255,) if len(col) == 3 else col, outline=(out + (255,)) if out else None, width=K * 2 if out else 0)
    return pts


def stone(d, x, y, r, base, rnd):
    sh, hi = shade(base, 0.72), light(base, 0.3)
    blob(d, x, y, r, r * 0.75, base, sh, rnd=rnd)
    blob(d, x - r * 0.25, y - r * 0.25, r * 0.4, r * 0.25, hi, rnd=rnd)


def stalk(d, x, y, ang, L, col, w=2):
    x2, y2 = x + math.cos(ang) * L, y + math.sin(ang) * L
    d.line((P(x), P(y), P(x2), P(y2)), fill=shade(col, 0.7) + (255,), width=K * (w + 2))
    d.line((P(x), P(y), P(x2), P(y2)), fill=col + (255,), width=K * w)


def finish(im, name, out):
    a = resize_premult(np.asarray(im), (C, C))
    a = sharpen_alpha(a)
    a = np.dstack([snap_to_palette(a[..., :3], a[..., 3], PAL), a[..., 3]])
    ys, xs = np.nonzero(a[..., 3] > 0)
    Image.fromarray(a, "RGBA").save(out / f"decal_{name}.png")
    print(f"decal_{name}.png nội dung {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1}"
          f"{' CHẠM MÉP' if xs.min() == 0 or ys.min() == 0 or xs.max() == C - 1 or ys.max() == C - 1 else ''}")


def scatter(rnd, n, r=95, cx=128, cy=128, ell=0.75):
    for _ in range(n):
        t = rnd.uniform(0, 2 * math.pi)
        rr = r * math.sqrt(rnd.random())
        yield cx + math.cos(t) * rr, cy + math.sin(t) * rr * ell


