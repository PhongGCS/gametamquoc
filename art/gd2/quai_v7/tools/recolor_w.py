"""Đổi phần đỏ của vũ khí có sẵn sang màu phe (0 credit): recolor_w.py <src> <out> <hex tối> <hex sáng>."""
import sys
import numpy as np
from PIL import Image
src, out, c0, c1 = sys.argv[1:5]
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)  # noqa: E731
im = np.asarray(Image.open(src).convert("RGBA")).astype(float)
rgb, a = im[..., :3], im[..., 3]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
red = (a > 0) & (r > g + 35) & (r > b + 30) & (g < 150)
L = rgb.mean(-1)
lo, hi = np.percentile(L[red], 5), np.percentile(L[red], 95)
t = np.clip((L - lo) / max(1, hi - lo), 0, 1)[..., None]
new = np.where(red[..., None], hx(c0) * (1 - t) + hx(c1) * t, rgb)
Image.fromarray(np.dstack([new, a]).clip(0, 255).astype(np.uint8)).save(out)
print(out, "px đỏ", int(red.sum()))
