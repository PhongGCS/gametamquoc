"""Thất Tinh Đàn _anim (0 credit): 4 frame khói hương bay lên từ lư (cụm khói cel 2 tông xám, viền #5E6670, lặp liền)
+ cờ phấp phới (cột cờ đứng yên, mặt cờ lệch dọc theo sóng sin lệch pha). Frame 0 = prop_that_tinh_dan.png."""
import math
import numpy as np
from PIL import Image, ImageDraw
base = np.asarray(Image.open("work/prop_that_tinh_dan_base.png").convert("RGBA"))
H = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
N = 4
# vùng mặt cờ ở 1x: tìm theo màu xanh đen cờ (pixel tối xanh) trong dải y 150-200
a = base
flag_y0, flag_y1 = 154, 200
ai = base.astype(int)
blue = (ai[..., 2] > ai[..., 0] + 15) & (ai[..., 3] > 0) & (ai[..., 2] < 120)
cols = np.nonzero(blue[flag_y0:flag_y1].any(0))[0]
flags, st = [], cols[0]                           # các lá cờ = đoạn cột liên tục có màu cờ
for p, q in zip(cols, cols[1:]):
    if q - p > 2: flags.append((st, p)); st = q
flags.append((st, cols[-1]))
print("cờ", flags)
frames = []
for f in range(N):
    fr = base.copy()
    # cờ: dịch dọc từng cột theo sóng, biên độ tăng theo khoảng cách từ cột cờ (cột cờ = mép trái mỗi lá)
    band = base[flag_y0:flag_y1].copy()
    out = band.copy()
    for k, (x0, x1) in enumerate(flags):
        for x in range(x0 - 1, x1 + 3):
            u = max(0, x - x0) / (x1 - x0)            # 0 ở cột cờ -> 1 ở đuôi cờ
            dy = int(round(2.0 * u * math.sin(2 * math.pi * f / N + u * 3 + k)))
            if dy: out[:, x] = np.roll(band[:, x], dy, 0)
    # cột cờ (nâu, hẹp) không được lắc: giữ nguyên pixel không phải cờ (cột + nền) ở hàng dưới lá cờ
    fr[flag_y0:flag_y1] = out
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    for i in range(3):
        t = ((f / N) + i / 3) % 1
        x = 256 + 4 * math.sin(t * 5 + i) + t * 8
        y = 208 - t * 30
        r = 2 + 3 * math.sin(min(t, .8) / .8 * math.pi * .5) * (1 - max(0, t - .7) / .3 * .7)
        dark = t < .3
        d.ellipse([x - r - 1, y - r * .8 - 1, x + r + 1, y + r * .8 + 1], fill=H("#5E6670"))
        d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=H("#9AA3AD" if dark else "#C7C3BA"))
    frames.append(np.asarray(im))
Image.fromarray(frames[0]).save("sprites/prop_that_tinh_dan.png")
Image.fromarray(np.concatenate(frames, 1)).save("sprites/prop_that_tinh_dan_anim.png")
print("ok", len(frames))
