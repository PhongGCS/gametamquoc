"""recolor_wpn.py <in> <out> : cán thương đỏ (w_thuong gốc) -> cán gỗ sơn đen (quân Tào, tránh đỏ Thục). Giữ độ sáng tương đối."""
import colorsys, sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).copy()
rgb = a[..., :3].astype(float) / 255
f = np.vectorize(colorsys.rgb_to_hls)
h, l, s = f(rgb[..., 0], rgb[..., 1], rgb[..., 2])
hd = h * 360
red = (a[..., 3] > 0) & ((hd < 25) | (hd > 330)) & (s > 0.3) & (l > 0.12)
# bóng -> #2B2321, nền -> #463C3A, sáng -> #6E6A62
cols = {0: (0x2B, 0x23, 0x21), 1: (0x46, 0x3C, 0x3A), 2: (0x6E, 0x6A, 0x62)}
lv = l[red]
k = np.where(lv < 0.30, 0, np.where(lv < 0.5, 1, 2))
a[red, :3] = np.array([cols[i] for i in k], np.uint8) if red.any() else a[red, :3]
Image.fromarray(a).save(sys.argv[2])
print("đổi", int(red.sum()), "px")
