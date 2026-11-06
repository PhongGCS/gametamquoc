"""ripple_anim.py <prop.png> <out_anim.png> <frames> — gợn nước lan vòng trên phần nước (điểm xanh lam) của prop, frame xếp ngang.
Vòng elip #8FD0E6 nở dần, lặp liền; chỉ vẽ trong mặt nạ nước nên không đổi silhouette/đáy. Frame 0 giữ nguyên ảnh tĩnh + vòng pha 0."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
src, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
a = np.asarray(Image.open(src).convert("RGBA")); H, W = a.shape[:2]
rgb = a[..., :3].astype(int)
water = (a[..., 3] > 0) & (rgb[..., 2] > rgb[..., 0] + 40) & (rgb[..., 2] > 120)
ys, xs = np.nonzero(water); cx, cy = xs.mean(), ys.mean()
rx, ry = (xs.max() - xs.min()) / 2, (ys.max() - ys.min()) / 2
frames = []
for i in range(n):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for k in range(2):
        t = ((i / n) + k / 2) % 1
        sx, sy = rx * (0.35 + 0.65 * t), ry * (0.35 + 0.65 * t)
        if t < 0.92:
            d.ellipse((cx - sx, cy - sy, cx + sx, cy + sy), outline=255, width=2)
    mm = (np.asarray(m) > 0) & water
    f = a.copy(); f[mm, :3] = (143, 208, 230)
    frames.append(f)
Image.fromarray(np.concatenate(frames, 1), "RGBA").save(out); print(out, W * n, H, int(water.sum()), "px nước")
