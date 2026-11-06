"""Hoàng Trung: giáp xanh ngọc Meshy hơi xám -> flatten ép thành xám. Lấy vùng xanh từ ảnh gốc (lọc trung vị 5),
tô lại 2 tông §6: chính #2E8B57, bóng #236830 (theo độ sáng gốc, ngưỡng trung vị vùng). Ghi đè work/rgba/npc_hoang_trung_v1.png."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
p = "work/rgba/npc_hoang_trung_v1.png"
o = Image.open("work/rgba/npc_hoang_trung_v1.orig.png").convert("RGBA")
src = np.asarray(o.convert("RGB").filter(ImageFilter.MedianFilter(5))).astype(int)
a = np.asarray(Image.open(p).convert("RGBA")).copy()
r, g, b = src[..., 0], src[..., 1], src[..., 2]
m = (a[..., 3] > 127) & (g > r + 12) & (g > b + 4) & (g > 60)
m = ndimage.binary_opening(m, iterations=1)
lum = src.sum(-1)
thr = np.median(lum[m])
a[m & (lum >= thr), :3] = (0x2E, 0x8B, 0x57)
a[m & (lum < thr), :3] = (0x23, 0x68, 0x30)
Image.fromarray(a).save(p)
print("tô lại", int(m.sum()), "px, ngưỡng", thr)
