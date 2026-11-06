"""anim.py — prop động vẽ bằng thuật toán (0 credit), vẽ @2x rồi finish_cell (mép sắc + bảng §6):
  prop_blaze(_anim)        lửa cháy nhà, ô 128, 6 frame: lưỡi lửa sin lệch pha, 3 lớp #FF7A2A/#FFD34D/#FFF1B0, viền #B8321A, tia lửa bay.
  prop_smoke(_anim)        cột khói, ô 256, 8 frame: cụm khói tròn cel 2 tông xám trôi lên, to dần rồi tan (co nhỏ) — lặp liền.
  prop_palace_well(_anim)  giếng hoàng cung ánh ngũ sắc, ô 256, 6 frame: 5 tia sáng màu (đỏ/vàng/lục/lam/tím) nhịp sáng lệch pha + đốm sáng bay lên,
                           miệng giếng loé sáng; thành giếng phía trước vẽ đè lại."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import finish_cell
from proc_terrain import hexrgb

def save(name, frames2x, cell):
    ones = [finish_cell(f, (cell, cell))[1] for f in frames2x]
    ymax = max(np.nonzero(o[..., 3] > 128)[0].max() for o in ones)
    dy = (cell - 9) - ymax                                         # đáy thấp nhất mọi frame = cao ô − 9 (pivot cách đáy 8)
    if dy:
        frames2x = [np.roll(f, 2 * dy, 0) for f in frames2x]
        ones = [finish_cell(f, (cell, cell))[1] for f in frames2x]
    Image.fromarray(ones[0]).save(f"sprites/{name}.png")
    Image.fromarray(np.concatenate(ones, 1)).save(f"sprites/{name}_anim.png")
    for i, o in enumerate(ones):
        ys, xs = np.nonzero(o[..., 3] > 128)
        if i == 0: print(name, "frame0", xs.min(), xs.max(), ys.min(), ys.max())
        assert ys.max() <= cell - 9 and xs.min() > 0 and xs.max() < cell - 1 and ys.min() > 0, (name, i, ys.max())

def flame_poly(cx, base, w, h, lean):
    pts = []
    for t in np.linspace(0, math.pi, 24):          # nửa dưới tròn + đỉnh nhọn
        x = cx - w * math.cos(t); y = base - w * 0.55 * math.sin(t) * 0.6
        pts.append((x, y))
    pts = [(cx - w, base - w * 0.3)] + [(cx - w * 0.75, base - h * 0.45), (cx + lean, base - h), (cx + w * 0.75, base - h * 0.45), (cx + w, base - w * 0.3)]
    bot = [(cx + w * math.cos(t), base - w * 0.3 + w * 0.45 * math.sin(t)) for t in np.linspace(0, math.pi, 12)]
    return pts + bot

def blaze(name="prop_blaze", k2=1):
    C = 256 * k2; B = C - 18; frames = []
    tongues = [(a * k2, b * k2, c * k2, p) for a, b, c, p in [(-38, 22, 70, 0.0), (-14, 30, 120, 1.3), (14, 28, 150, 2.6), (40, 22, 82, 4.0), (0, 24, 100, 5.1)]]
    for f in range(6):
        im = Image.new("RGBA", (C, C), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        ph = 2 * math.pi * f / 6
        for layer, col, k in (("o", "#B8321A", 1.0), ("m", "#FF7A2A", 0.86), ("y", "#FFD34D", 0.6), ("c", "#FFF1B0", 0.32)):
            for dx, w, h, p in tongues:
                hh = h * (1 + 0.16 * math.sin(ph + p)) * k; ww = w * (1.0 if k == 1 else k * 1.05) + (4 if layer == "o" else 0)
                lean = 8 * k2 * math.sin(ph * 1 + p * 1.7)
                d.polygon(flame_poly(C // 2 + dx * (1 if k > .5 else .7), B - (0 if k > .5 else 4), ww + (5 * k2 if layer == "o" else 0), hh + (5 * k2 if layer == "o" else 0), lean),
                          fill=hexrgb(col))
        for i in range(4):                                         # tia lửa
            t = ((f / 6) + i / 4) % 1
            x = C // 2 + 46 * k2 * math.sin(i * 2.3 + t * 3); y = B - (120 + t * 100) * k2
            if t > 0.8: continue
            r = (6 * (1 - t) + 5) * k2
            d.ellipse([x - r, y - r, x + r, y + r], fill=hexrgb(["#FFF1B0", "#FFD34D", "#FF7A2A", "#FFD34D"][i]))
        frames.append(np.asarray(im))
    save(name, frames, 128 * k2)

def blaze_big():
    blaze("prop_blaze_big", 2)

def smoke():
    C = 512; B = C - 20; N = 8; frames = []
    puffs = 7
    for f in range(N):
        im = Image.new("RGBA", (C, C), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        items = []
        for i in range(puffs):
            t = ((f / N) + i / puffs) % 1                          # 0 = chân, 1 = đỉnh
            y = B - 30 - t * 400; x = C // 2 + 40 * math.sin(t * 4 + i) + t * 50
            r = (22 + 60 * math.sin(min(t, .85) / .85 * math.pi * .5)) * (1 - max(0, t - .7) / .3 * .8)
            items.append((t, x, y, r))
        for t, x, y, r in sorted(items, key=lambda q: -q[0]):      # khói cao vẽ trước, khói thấp đè lên
            dark = t < 0.35
            d.ellipse([x - r - 4, y - r * .8 - 4, x + r + 4, y + r * .8 + 4], fill=hexrgb("#5E6670"))
            d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=hexrgb("#6E6A62" if dark else "#9AA3AD"))
            d.ellipse([x - r * .75, y - r * .8 + 2, x + r * .45, y + r * .25], fill=hexrgb("#8C8579" if dark else "#C7C3BA"))
        frames.append(np.asarray(im))
    save("prop_smoke", frames, 256)

def well():
    w = np.asarray(Image.open("sprites/prop_palace_well@2x.png").convert("RGBA"))
    C = w.shape[0]; FRONT = 318; cx, my = 255, 292
    cols = ["#E5352B", "#FFD34D", "#7EE07E", "#6FE3FF", "#B36BFF"]
    frames = []
    for f in range(6):
        ph = 2 * math.pi * f / 6
        lay = Image.new("RGBA", (C, C), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse([cx - 70, my - 26, cx + 70, my + 26], fill=hexrgb("#FFF6C8") + (230,))
        for i, c in enumerate(cols):
            a = 0.5 + 0.5 * math.sin(ph + i * 2 * math.pi / 5)
            bx = cx + (i - 2) * 26; top = my - 150 - 70 * a; hw = 9 + 5 * a
            d.polygon([(bx - hw, my), (bx - hw * .35 + (i - 2) * 6, top), (bx + hw * .35 + (i - 2) * 6, top), (bx + hw, my)],
                      fill=hexrgb(c) + (int(150 + 90 * a),))
        for i in range(6):
            t = ((f / 6) + i / 6) % 1
            x = cx + 60 * math.sin(i * 1.9) * (0.4 + t * .6); y = my - 20 - t * 230; r = 6 * (1 - t) + 3
            d.ellipse([x - r, y - r, x + r, y + r], fill=hexrgb(cols[i % 5]))
            d.ellipse([x - r * .4, y - r * .4, x + r * .4, y + r * .4], fill=hexrgb("#FFFFFF"))
        base = Image.fromarray(w.copy()); base.alpha_composite(lay)
        b = np.asarray(base).copy(); b[FRONT:] = w[FRONT:]             # thành trước đè lại
        b[FRONT:][w[FRONT:, ..., 3] == 0] = np.asarray(base)[FRONT:][w[FRONT:, ..., 3] == 0]
        frames.append(b)
    save("prop_palace_well", frames, 256)

for fn in sys.argv[1:] or ["blaze", "blaze_big", "smoke", "well"]:
    globals()[fn]()
