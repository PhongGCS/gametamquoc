"""text.py <src> <out> "<chữ>|x0,y0,x1,y1|#màu|v|h" ... — viết chữ phồn thể (LXGW WenKai TC Medium, OFL) vào khung trên ảnh gốc trước hậu kỳ.
v = dọc, h = ngang. Thêm "soot|x0,y0,x1,y1|seed" = ám muội (tối loang mềm, bỏ qua nền magenta)."""
import sys, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = str(Path(__file__).resolve().parents[3] / "ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf")
src, out, *specs = sys.argv[1:]
im = Image.open(src).convert("RGB")
for s in specs:
    p = s.split("|")
    x0, y0, x1, y1 = map(int, p[1].split(","))
    if p[0] == "soot":
        rnd = random.Random(int(p[2])); m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
        for _ in range(14):
            cx, cy = rnd.randint(x0, x1), rnd.randint(y0, y1); r = rnd.randint(18, 45)
            d.ellipse([cx - r, cy - r * 1.3, cx + r, cy + r * .7], fill=rnd.randint(110, 170))
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(10))).astype(float)[..., None] / 255
        a = np.asarray(im).astype(float); mag = (np.minimum(a[..., 0], a[..., 2]) - a[..., 1] > 120)[..., None]
        a = np.where(mag, a, a * (1 - .6 * m) + np.array([43, 35, 33]) * .6 * m * 0.5)
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); continue
    txt, col, mode = p[0], p[2], p[3]
    d = ImageDraw.Draw(im); w, h = x1 - x0, y1 - y0; k = len(txt)
    fs = int(min(w * .85, h * .85 / k)) if mode == "v" else int(min(h * .8, w * .9 / k))
    f = ImageFont.truetype(FONT, fs)
    for i, ch in enumerate(txt):
        bb = d.textbbox((0, 0), ch, font=f); cw, chh = bb[2] - bb[0], bb[3] - bb[1]
        if mode == "v":
            cx, cy = x0 + w / 2, y0 + (h - k * fs * 1.05) / 2 + fs * 1.05 * (i + .5)
        else:
            cx, cy = x0 + (w - k * fs * 1.05) / 2 + fs * 1.05 * (i + .5), y0 + h / 2
        d.text((cx - cw / 2 - bb[0], cy - chh / 2 - bb[1]), ch, font=f, fill=col)
im.save(out)
