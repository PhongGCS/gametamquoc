"""Side Viên Thuật: ảnh pro vẽ hạt rèm mũ màu ngọc xanh, down/up vàng -> tô vùng xanh (trên vai, y<330) sang vàng kim.
  python recolor_beads.py <in.png> <out.png>"""
import sys, colorsys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
H, W = a.shape[:2]
yy = np.mgrid[:H, :W][0]
r, g, b = a[..., 0], a[..., 1], a[..., 2]
green = (g > r + 15) & (g > b - 10) & (yy < 330)
lum = a.mean(-1)
out = a.copy()
dark = green & (lum < 110); mid = green & (lum >= 110) & (lum < 175); light = green & (lum >= 175)
out[dark] = (0x9A, 0x6E, 0x1E); out[mid] = (0xD4, 0xA5, 0x37); out[light] = (0xE8, 0xC5, 0x47)
print("tô lại", int(green.sum()), "điểm ảnh")
Image.fromarray(out.astype(np.uint8)).save(sys.argv[2])
