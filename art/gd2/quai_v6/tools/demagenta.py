"""Xoá điểm ảnh ám magenta còn sót trong ảnh đã tách nền (thay bằng màu điểm gần nhất không ám)."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
for p in [x for x in sys.argv[1:] if not x.startswith('--')]:
    a = np.asarray(Image.open(p).convert("RGBA")).copy()
    r, g, b = (a[..., i].astype(int) for i in range(3))
    bad = (a[..., 3] > 0) & (r > 170) & (b > 170) & (g < 110) & (abs(r - b) < 70)
    if "--wide" in sys.argv:   # magenta tối (nền lọt qua khe) — KHÔNG dùng cho ảnh có áo tím
        mn = np.minimum(r, b)
        bad |= (a[..., 3] > 0) & (r > 60) & (b > 0.45 * r) & (r > 0.6 * b) & (g < 0.55 * mn)
    # theo sắc độ: hồng-magenta (hue 295–345°, bão hoà) = ám nền -> thay (áo tím hue ~266° không bị đụng)
    mx = np.maximum(np.maximum(r, g), b); mn3 = np.minimum(np.minimum(r, g), b)
    dl = np.maximum(mx - mn3, 1)
    hue = np.where(mx == r, ((g - b) / dl) % 6, np.where(mx == g, (b - r) / dl + 2, (r - g) / dl + 4)) * 60
    sat = (mx - mn3) / np.maximum(mx, 1)
    if "--hue" in sys.argv:
        bad |= (a[..., 3] > 0) & (hue > 300) & (hue < 335) & (sat > 0.4) & (mx > 50)
    # điểm trong suốt / bán trong suốt còn giữ RGB magenta -> đổi RGB về màu viền (không lem khi nội suy)
    semi = (a[..., 3] < 255) & (r > 120) & (b > 120) & (g < 90)
    a[semi, :3] = (42, 26, 18)
    a[a[..., 3] == 0, :3] = 0
    bad &= a[..., 3] > 0
    if True:
        _, (iy, ix) = ndimage.distance_transform_edt(bad | (a[..., 3] == 0), return_indices=True)
        a[bad, :3] = a[iy[bad], ix[bad], :3]
        Image.fromarray(a).save(p)
    print(p.split('/')[-1], int(bad.sum()))
