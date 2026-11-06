"""anim_v5b.py — prop động Ô Sào (0 credit), vẽ @2x rồi finish_cell (mép sắc + bảng §6). Dựa map_v3/tools/anim.py, THÊM VIỀN TỐI #2A1A12
(AD chê lửa script map_v3 thiếu viền):
  prop_wuchao_grain_stack_burning(_anim)  đụn lương cháy, ô 256, 6 frame: nền = prop_wuchao_grain_stack_burnt@2x (nano), lửa script
                                           3 cụm (đỉnh + 2 sườn) lưỡi sin lệch pha, 5 lớp viền #2A1A12 -> #B8321A -> #FF7A2A -> #FFD34D -> #FFF1B0, tia lửa có viền.
  prop_wuchao_smoke(_anim)                 cột khói đen kho lương, ô 256, 8 frame: cụm khói tròn cel 3 tông (than/tro/xám) viền #2A1A12, trôi lên, lặp liền."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import finish_cell  # noqa: E402
from proc_terrain import hexrgb  # noqa: E402

OUTL = hexrgb("#2A1A12")


def save(name, frames2x, cell):
    ones = [finish_cell(f, (cell, cell))[1] for f in frames2x]
    ymax = max(np.nonzero(o[..., 3] > 128)[0].max() for o in ones)
    dy = (cell - 9) - ymax
    if dy:
        frames2x = [np.roll(f, 2 * dy, 0) for f in frames2x]
        ones = [finish_cell(f, (cell, cell))[1] for f in frames2x]
    Image.fromarray(ones[0]).save(f"sprites/{name}.png")
    Image.fromarray(np.concatenate(ones, 1)).save(f"sprites/{name}_anim.png")
    for i, o in enumerate(ones):
        ys, xs = np.nonzero(o[..., 3] > 128)
        if i == 0:
            print(name, "frame0 bbox", xs.min(), ys.min(), xs.max(), ys.max())
        assert ys.max() <= cell - 9 and xs.min() > 0 and xs.max() < cell - 1 and ys.min() > 0, (name, i, ys.min(), ys.max())


def flame_poly(cx, base, w, h, lean):
    pts = [(cx - w, base - w * 0.3), (cx - w * 0.75, base - h * 0.45), (cx + lean, base - h), (cx + w * 0.75, base - h * 0.45), (cx + w, base - w * 0.3)]
    bot = [(cx + w * math.cos(t), base - w * 0.3 + w * 0.45 * math.sin(t)) for t in np.linspace(0, math.pi, 12)]
    return pts + bot


LAYERS = (("#2A1A12", 1.0, 7), ("#B8321A", 1.0, 0), ("#FF7A2A", 0.84, 0), ("#FFD34D", 0.58, 0), ("#FFF1B0", 0.3, 0))


def fire_group(d, cx, base, scale, tongues, ph):
    """1 cụm lửa: các lưỡi (dx, w, h, pha). Vẽ theo lớp: viền tối bao ngoài cả cụm trước, rồi các lớp màu."""
    for col, k, grow in LAYERS:
        for dx, w, h, p in tongues:
            hh = h * scale * (1 + 0.17 * math.sin(ph + p)) * k + grow
            ww = w * scale * (1.0 if k == 1 else k * 1.05) + grow
            lean = 7 * scale * math.sin(ph + p * 1.7)
            d.polygon(flame_poly(cx + dx * scale * (1 if k > .5 else .7), base - (0 if k > .5 else 4 * scale), ww, hh, lean), fill=hexrgb(col))


def spark(d, x, y, r, col):
    d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=OUTL)
    d.ellipse([x - r, y - r, x + r, y + r], fill=hexrgb(col))


def grain_stack_burning():
    base = np.asarray(Image.open("sprites/prop_wuchao_grain_stack_burnt@2x.png").convert("RGBA"))
    C = base.shape[0]
    ys, xs = np.nonzero(base[..., 3] > 128)
    x0, x1, top, bot = xs.min(), xs.max(), ys.min(), ys.max()
    cx = (x0 + x1) // 2
    W = x1 - x0
    groups = [  # (cx, base_y, scale, tongues)
        (cx + 20, top + 80, 1.1, [(-34, 22, 80, 0.0), (-10, 28, 120, 1.3), (16, 26, 140, 2.6), (40, 20, 86, 4.0)]),
        (x0 + W * 0.2, top + 175, 0.8, [(-20, 20, 80, 0.7), (4, 24, 120, 2.0), (26, 18, 70, 3.4)]),
        (x0 + W * 0.8, top + 150, 0.85, [(-22, 20, 90, 1.1), (2, 24, 130, 2.9), (24, 18, 76, 4.4)]),
    ]
    frames = []
    for f in range(6):
        ph = 2 * math.pi * f / 6
        im = Image.fromarray(base.copy())
        lay = Image.new("RGBA", (C, C), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for gx, gy, sc, tg in groups:
            fire_group(d, gx, gy, sc, tg, ph + gx * 0.01)
        for i in range(5):  # tia lửa bay lên, có viền
            t = ((f / 6) + i / 5) % 1
            if t > 0.75:
                continue
            x = cx + 70 * math.sin(i * 2.3 + t * 3)
            y = top - 20 - t * 60
            spark(d, x, y, 7 * (1 - t) + 4, ["#FFF1B0", "#FFD34D", "#FF7A2A", "#FFD34D", "#FFF1B0"][i])
        im.alpha_composite(lay)
        frames.append(np.asarray(im))
    save("prop_wuchao_grain_stack_burning", frames, 256)


def smoke():
    C = 512
    B = C - 20
    N = 8
    puffs = 7
    frames = []
    for f in range(N):
        im = Image.new("RGBA", (C, C), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        items = []
        for i in range(puffs):
            t = ((f / N) + i / puffs) % 1
            y = B - 30 - t * 400
            x = C // 2 + 40 * math.sin(t * 4 + i) + t * 50
            r = (22 + 60 * math.sin(min(t, .85) / .85 * math.pi * .5)) * (1 - max(0, t - .7) / .3 * .8)
            items.append((t, x, y, r))
        srt = sorted(items, key=lambda q: -q[0])
        for t, x, y, r in srt:  # viền ngoài toàn cột trước
            d.ellipse([x - r - 6, y - r * .8 - 6, x + r + 6, y + r * .8 + 6], fill=OUTL)
        for t, x, y, r in srt:
            dark = t < 0.4
            d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=hexrgb("#524D4A" if dark else "#6E6A62"))
            d.ellipse([x - r * .75, y - r * .8 + 3, x + r * .45, y + r * .25], fill=hexrgb("#6E6A62" if dark else "#9C8F85"))
            d.ellipse([x - r * .55, y - r * .7 + 3, x - r * .05, y - r * .2], fill=hexrgb("#9C8F85" if dark else "#C7C3BA"))
        frames.append(np.asarray(im))
    save("prop_wuchao_smoke", frames, 256)


if __name__ == "__main__":
    for fn in sys.argv[1:] or ["grain_stack_burning", "smoke"]:
        globals()[fn]()
