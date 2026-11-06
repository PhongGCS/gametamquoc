"""Triệu Vân: bỏ mũi thương dưới (thương vác chéo sau lưng chỉ còn mũi trên vai). Xoá mọi điểm ảnh bên trái mép áo choàng
trong dải y 820-1070, rồi kẻ lại viền áo choàng chỗ cán thương từng che. In-place trên work/rgba (bản gốc: .2tips.png)."""
import numpy as np
from PIL import Image
src = "work/rgba/npc_trieu_van_v1.2tips.png"
a = np.asarray(Image.open(src).convert("RGBA")).copy()
edge = lambda y: 225 - (y - 865) * 15 / 135          # mép ngoài viền trái áo choàng
for y in range(820, 1070):
    a[y, :int(edge(y)) - 4, 3] = 0
Image.fromarray(a).save("work/rgba/npc_trieu_van_v1.png")
# kẻ lại viền tối 6 px ở mép vừa cắt (chỉ trong dải đã xoá, x < 260); xoá vụn cán thương còn sót sát mép
from scipy import ndimage
op = a[..., 3] > 127
band = np.zeros_like(op); band[815:1075, :260] = True
lab, n = ndimage.label(op)
big = np.bincount(lab.ravel())[1:].argmax() + 1
a[(lab != big) & op, 3] = 0; op = a[..., 3] > 127
ring = ndimage.binary_dilation(op, iterations=6) & ~op & band
a[ring] = (42, 26, 18, 255)
# vụn nâu cán thương (#6B3A22-ish) ngay mép trên: tô thành màu viền
reg = a[830:880, 200:240].astype(int)
brown = (reg[..., 3] > 0) & (reg[..., 0] > 80) & (reg[..., 0] < 150) & (reg[..., 1] < 90) & (reg[..., 2] < 70)
reg[brown] = (42, 26, 18, 255); a[830:880, 200:240] = reg
Image.fromarray(a).save("work/rgba/npc_trieu_van_v1.png")
