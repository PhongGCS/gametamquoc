"""Viên Thiệu: viền magenta sót (nếp áo choàng đỏ sẫm pha tím) bị lượng tử về màu tím Độc §6 -> đổi sang đỏ sẫm áo choàng
  (màu §6 gần nhất trong bảng đỏ), chỉ cho boss không có màu tím thật.  python fix_purple.py <sheet.png> ..."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import palette_from_style_guide
pal = np.array([tuple(int(v) for v in c) for c in palette_from_style_guide()[1]])
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA")).copy()
    c = a[..., :3].astype(int)
    m = (a[..., 3] > 0) & (c[..., 2] > c[..., 1] + 30) & (c[..., 2] > c[..., 0] + 20)
    if m.any():
        # chọn màu bảng gần nhất trong số màu "đỏ" (R lớn nhất kênh)
        reds = pal[(pal[:, 0] > pal[:, 2] + 20) & (pal[:, 0] > pal[:, 1] + 20)]
        dark = reds[np.argmin(reds.sum(1))]
        a[m, :3] = dark
    print(p, "đổi", int(m.sum()), "điểm tím ->", tuple(int(v) for v in (dark if m.any() else [0, 0, 0])))
    Image.fromarray(a).save(p)
