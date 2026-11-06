"""anim_v6.py — lau sậy CHÁY Bác Vọng Pha (0 credit): nền = prop_bowang_reeds@2x (nano) ám cháy (thân sẫm, bông lau -> tro),
lửa script 4 cụm dọc ngọn bãi lau (hàm fire_group/spark của anim_v5b: 5 lớp, CÓ VIỀN TỐI #2A1A12), 6 frame ô 256, 8 fps.
  tools/py tools/anim_v6.py  -> sprites/prop_bowang_reeds_burning.png + _anim.png"""
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from anim_v5b import fire_group, spark, save  # noqa: E402


def scorch(base):
    a = base.astype(float)
    rgb = a[..., :3]
    lum = rgb.mean(-1, keepdims=True)
    ash = np.array([110, 106, 98.])   # tro #6E6A62
    char = np.array([82, 77, 74.])
    yy = np.arange(a.shape[0])[:, None, None] / a.shape[0]
    tgt = np.where(lum > 200, ash, char * 0.6 + rgb * 0.4)
    k = np.clip(1.2 - yy * 1.1, 0.35, 0.9)          # ngọn cháy nặng hơn gốc
    out = rgb * (1 - k) + tgt * k
    outl = np.all(base[..., :3] < 60, -1)
    out[outl] = rgb[outl]
    return np.dstack([out, a[..., 3]]).clip(0, 255).astype(np.uint8)


def reeds_burning():
    base = scorch(np.asarray(Image.open("sprites/prop_bowang_reeds@2x.png").convert("RGBA")))
    C = base.shape[0]
    ys, xs = np.nonzero(base[..., 3] > 128)
    x0, x1, top = xs.min(), xs.max(), ys.min()
    W = x1 - x0
    T = [(-26, 20, 90, 0.0), (-4, 26, 130, 1.4), (20, 22, 100, 2.7)]
    groups = [(x0 + W * f, top + 120 + (14 if i % 2 else 0), sc, T) for i, (f, sc) in enumerate([(0.14, .8), (0.38, 1.0), (0.62, .95), (0.86, .8)])]
    frames = []
    for f in range(6):
        ph = 2 * math.pi * f / 6
        im = Image.fromarray(base.copy())
        lay = Image.new("RGBA", (C, C), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i, (gx, gy, sc, tg) in enumerate(groups):
            fire_group(d, gx, gy, sc, tg, ph + i * 1.9)
        for i in range(6):
            t = ((f / 6) + i / 6) % 1
            if t > 0.75: continue
            x = x0 + W * (0.15 + 0.14 * i) + 20 * math.sin(t * 4 + i)
            y = top - 10 - t * 60
            spark(d, x, y, 6 * (1 - t) + 3, ["#FFF1B0", "#FFD34D", "#FF7A2A"][i % 3])
        im.alpha_composite(lay)
        frames.append(np.asarray(im))
    save("prop_bowang_reeds_burning", frames, 256)


if __name__ == "__main__":
    reeds_burning()
