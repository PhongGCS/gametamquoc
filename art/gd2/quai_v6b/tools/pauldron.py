"""pauldron.py — Hứa Chử down: nano 2 lần đều để giáp vai ở vai TRÁI nhân vật (bên phải ảnh), lần 3 xoá mất giáp.
Ghép 0 credit: cắt giáp vai từ ảnh down2 (work/rgba/hua_chu_d2.png), lật gương, đặt lên vai PHẢI nhân vật (bên trái ảnh)
của ảnh down3 (work/rgba/hua_chu_down.png), rồi vẽ lại râu/đầu đè lên (giữ thứ tự lớp: đầu trên giáp)."""
import sys
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage
R = "work/rgba/"
d2 = np.asarray(Image.open(R + "hua_chu_d2.png").convert("RGBA")).astype(float)
d3 = Image.open(R + "hua_chu_down.png").convert("RGBA")
H, W = d2.shape[:2]
r, g, b, a = (d2[..., i] / 255 for i in range(4))
mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
sat = (mx - mn) / np.maximum(mx, 1e-3)
yy, xx = np.mgrid[0:H, 0:W]
# vùng giáp vai trong down2 (bên phải ảnh), bỏ da (cam bão hoà)
reg = (xx > 492) & (yy > 322) & (yy < 600) & (xx < 775) & (a > 0.5)
skin = (sat > 0.38) & (r > 0.55)
m = reg & ~skin
m = ndimage.binary_opening(m, iterations=2)
lab, n = ndimage.label(m)
sizes = ndimage.sum(m, lab, range(1, n + 1))
m = lab == (1 + int(np.argmax(sizes)))
m = ndimage.binary_fill_holes(m)
m = ndimage.binary_dilation(m, iterations=3) & (a > 0.5) & reg   # lấy cả viền
piece = np.zeros((H, W, 4), np.uint8)
piece[m] = d2[m].astype(np.uint8)
P = ImageOps.mirror(Image.fromarray(piece))
dx, dy, s = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
P = P.resize((int(W * s), int(H * s)), Image.LANCZOS)
out = d3.copy()
layer = Image.new("RGBA", d3.size, (0, 0, 0, 0)); layer.alpha_composite(P, (dx, dy))
out.alpha_composite(layer)
# đầu/râu đè lại: điểm ảnh râu (tối) + mặt trong vùng đầu của down3
o3 = np.asarray(d3).astype(float) / 255
lum = o3[..., :3].mean(-1)
head = (yy < 430) & (xx > 225) & (xx < 480) & (o3[..., 3] > 0.5) & ((lum < 0.3) | (yy < 330))
head = ndimage.binary_dilation(head, iterations=1) & (o3[..., 3] > 0.5) & (yy < 435) & (xx > 222) & (xx < 482)
arr = np.asarray(out).copy(); arr[head] = np.asarray(d3)[head]
Image.fromarray(arr).save(R + "hua_chu_down_p.png")
print("giáp", int(m.sum()), "px")
