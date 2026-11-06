"""boat_anim.py — prop_yanjin_ferry_anim: đò ngang neo dập dềnh, 6 frame (1536×256). 0 credit.
Dời nguyên cột điểm ảnh theo chiều dọc (nghiêng nhẹ ±2 px ở mũi/đuôi + nhấp nhô 0..2 px) -> không sinh màu mới;
mỗi frame chuẩn hoá để điểm thấp nhất vẫn ở y=247 (pivot cách đáy 8)."""
import math
import numpy as np
from PIL import Image
a = np.asarray(Image.open("sprites/prop_yanjin_ferry.png").convert("RGBA"))
H, W = a.shape[:2]
ys, xs = np.nonzero(a[..., 3] > 0); cx = (xs.min() + xs.max()) / 2; half = (xs.max() - xs.min()) / 2
frames = []
for f in range(6):
    t = 2 * math.pi * f / 6
    bob = 1 + math.sin(t)                    # 0..2 nổi lên
    tilt = 2.0 * math.cos(t)                 # mũi phải lên/xuống ±2
    sh = {x: round(-bob - tilt * (x - cx) / half) for x in range(W)}
    m = max(sh[x] for x in range(xs.min(), xs.max() + 1))
    fr = np.zeros_like(a)
    for x in range(W):
        fr[:, x] = np.roll(a[:, x], sh[x] - m, 0)
    fr = np.roll(fr, (H - 9) - np.nonzero(fr[..., 3] > 0)[0].max(), 0)
    assert np.nonzero(fr[..., 3] > 0)[0].max() == H - 9
    frames.append(fr)
Image.fromarray(np.concatenate(frames, 1)).save("sprites/prop_yanjin_ferry_anim.png")
print("prop_yanjin_ferry_anim", 6 * W, H)
