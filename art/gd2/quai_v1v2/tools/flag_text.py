"""flag_text <rgba_name> <x0> <y0> <x1> <y1> <chữ>: xoá chữ trong ô vải (tô màu vàng trung vị), viết lại bằng font OFL
art/ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf (phồn thể), màu đỏ sẫm lấy từ chữ cũ. Ghi đè work/rgba/<name>.png."""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
n, x0, y0, x1, y1, ch = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
p = f"work/rgba/{n}.png"; im = Image.open(p).convert("RGBA"); a = np.asarray(im).copy()
reg = a[y0:y1, x0:x1, :3].reshape(-1, 3).astype(int)
yel = reg[(reg[:, 0] > 180) & (reg[:, 1] > 140)]
red = reg[(reg[:, 0] > 100) & (reg[:, 1] < 70) & (reg[:, 2] < 70)]
cy = tuple(int(v) for v in np.median(yel, 0)); cr = tuple(int(v) for v in np.median(red, 0)) if len(red) else (142, 42, 34)
a[y0:y1, x0:x1, :3] = cy
im = Image.fromarray(a); d = ImageDraw.Draw(im)
F = Path(__file__).resolve().parents[3] / "ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf"
size = int(min(x1 - x0, y1 - y0) * 0.82); f = ImageFont.truetype(str(F), size)
bb = d.textbbox((0, 0), ch, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
d.text(((x0 + x1 - w) / 2 - bb[0], (y0 + y1 - h) / 2 - bb[1]), ch, font=f, fill=cr + (255,),
       stroke_width=max(2, size // 40), stroke_fill=cr + (255,))
im.save(p); print(n, "vàng", cy, "đỏ", cr, "cỡ", size)
