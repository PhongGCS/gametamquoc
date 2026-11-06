"""Chuẩn bị ảnh gốc Thất Tinh Đàn (v2 pro): xoá sợi khói hương AI vẽ (khói làm bằng _anim), vẽ mỗi cờ 1 sao tròn
(7 cờ = 7 sao Bắc Đẩu). Ra work/src_that_tinh_dan.png."""
from PIL import Image, ImageDraw
import numpy as np
im = Image.open("source/raw/prop_that_tinh_dan_v2.png").convert("RGB")
a = np.asarray(im).copy()
# khói: pixel sáng/xám nhạt trên đỉnh nhang
a[160:178, 560:572] = (255, 0, 255); a[160:178, 581:640] = (255, 0, 255)
reg = a[120:200, 560:640].astype(int)
smoke = (reg.min(-1) > 150) | ((abs(reg[..., 0] - reg[..., 2]) < 40) & (reg[..., 1] > 120))
smoke[:, 12:21] = False   # cột cờ giữa x 572-580
reg[smoke] = (255, 0, 255); a[120:178, 560:640] = reg[:58]
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
for cx in (352, 437, 522, 607, 692, 777, 862):
    cy, r = 113, 12
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=(42, 26, 18))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(244, 230, 184))
    d.ellipse([cx - r + 4, cy - r + 3, cx + 1, cy], fill=(255, 250, 230))
im.save("work/src_that_tinh_dan.png")
