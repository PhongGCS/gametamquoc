"""
gear/P56/muu/nu/tools/recolor_robe.py <phẩm> <dir> — ảnh pro nữ P5 side vẽ áo dài + tay áo TRẮNG NGÀ trong khi down/up
vẽ áo đen-lam -> đổi vùng vải trắng LỚN (mở hình thái r=5, bỏ nét viền trắng mảnh ở dải lam) sang màu vải lam-xám nguồn
(hue 215, sat 0,35, value = độ sáng × 0,62) để bước tone_p5 xử lý như vải áo của các hướng khác. Chạy SAU prep/fixfeet, TRƯỚC split.
Bản trước khi đổi: work/rgba/<tên>_v1_orig.png.
"""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

N = Path(__file__).resolve().parents[1]
tier, d = sys.argv[1], sys.argv[2]
p = N / f"work/rgba/muu_nu_{tier}_{d}_v1.png"
bk = p.with_name(p.stem + "_orig.png")
if not bk.exists():
    bk.write_bytes(p.read_bytes())
im = np.asarray(Image.open(bk).convert("RGBA")).copy()
rgb = im[..., :3].astype(float) / 255
mx, mn = rgb.max(-1), rgb.min(-1)
sat = (mx - mn) / np.maximum(mx, 1e-6)
lum = rgb @ np.array([0.299, 0.587, 0.114]) * 255
H = im.shape[0]
yy = np.arange(H)[:, None]
ivory = (im[..., 3] > 0) & (sat < 0.38) & (lum > 120) & (yy > 600)       # dưới cổ (không đụng mặt / mũ)
big = ndimage.binary_opening(ivory, structure=np.ones((3, 3)), iterations=5)
big = ndimage.binary_propagation(big, mask=ivory)                          # lấy lại mép vùng lớn (không lấy nét mảnh)
lab, n = ndimage.label(big)
if n:
    sz = ndimage.sum(big, lab, range(1, n + 1))
    big = np.isin(lab, 1 + np.nonzero(sz > 1500)[0])
# mép vùng lớn: lấy thêm điểm ngà / khử răng cưa (lum > 110, sat < 0,3) kề vùng lớn ≤ 3 px (không lấy nét trắng mảnh rời)
edge = (im[..., 3] > 0) & (sat < 0.4) & (lum > 100) & (yy > 600)
big |= edge & ndimage.binary_dilation(big, iterations=3)
v = np.clip(lum[big] / 255 * 0.62, 0, 1)
out = np.array([colorsys.hsv_to_rgb(215 / 360, 0.35, x) for x in v]) * 255
im[big, :3] = out.round().astype(np.uint8)
Image.fromarray(im).save(p)
print(f"{tier} {d}: đổi {int(big.sum())} px vải trắng sang vải lam-xám nguồn")
