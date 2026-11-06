"""boat_anim.py <tên prop> [biên độ nghiêng] — prop_<tên>_anim: thuyền neo dập dềnh, 6 frame ngang. 0 credit.
Dời nguyên cột điểm ảnh theo chiều dọc (nghiêng nhẹ ±tilt px ở mũi/đuôi + nhấp nhô 0..2 px) -> không sinh màu mới;
mỗi frame chuẩn hoá để điểm thấp nhất vẫn ở y=H-9 (pivot cách đáy 8). (map_v5 boat_anim tổng quát hoá)"""
import math, sys
import numpy as np
from PIL import Image
name = sys.argv[1]; T = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
a = np.asarray(Image.open(f"sprites/prop_{name}.png").convert("RGBA"))
H, W = a.shape[:2]
ys, xs = np.nonzero(a[..., 3] > 0); cx = (xs.min() + xs.max()) / 2; half = (xs.max() - xs.min()) / 2
frames = []
for f in range(6):
    t = 2 * math.pi * f / 6
    bob = 1 + math.sin(t); tilt = T * math.cos(t)
    sh = {x: round(-bob - tilt * (x - cx) / half) for x in range(W)}
    m = max(sh[x] for x in range(xs.min(), xs.max() + 1))
    fr = np.zeros_like(a)
    for x in range(W):
        fr[:, x] = np.roll(a[:, x], sh[x] - m, 0)
    fr = np.roll(fr, (H - 9) - np.nonzero(fr[..., 3] > 0)[0].max(), 0)
    assert np.nonzero(fr[..., 3] > 0)[0].max() == H - 9 and np.nonzero(fr[..., 3] > 0)[0].min() > 0
    frames.append(fr)
Image.fromarray(np.concatenate(frames, 1)).save(f"sprites/prop_{name}_anim.png")
print(f"prop_{name}_anim", 6 * W, H)
