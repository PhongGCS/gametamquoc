"""Side Trương Giác: ảnh pro vẽ tóc bạc, down/up tóc đen -> tô lại vùng tóc (xám, độ bão hoà thấp) thành tóc đen §6.
  python recolor_hair.py <in.png> <out.png>   (vùng: trên dải khăn, sau tai; râu / tóc mai giữ bạc)"""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int).copy()
H, W = a.shape[:2]
yy, xx = np.mgrid[:H, :W]
mx, mn = a.max(-1), a.min(-1)
lum = a.mean(-1)
grey = (mx - mn < 45) & (lum > 110)
zone = (yy < 300) | ((xx < 445) & (yy < 385)) | ((xx < 375) & (yy < 520))
m = grey & zone
light = m & (lum > 190)
a[m] = (0x2B, 0x23, 0x21)
a[light] = (0x45, 0x3A, 0x36)
print("tô lại", int(m.sum()), "điểm ảnh")
Image.fromarray(a.astype(np.uint8)).save(sys.argv[2])
