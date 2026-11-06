"""cut.py <sheet.png> <name1> [name2 ...] — tách các vật trên nền magenta theo thành phần liên thông lớn (gộp mảnh gần nhau),
thứ tự hàng trên→dưới, trái→phải; lưu work/src_<name>.png (cắt + lề 24 px nền magenta). Tên '-' = bỏ."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import remove_background
sheet, *names = sys.argv[1:]
im = Image.open(sheet).convert("RGB"); a = np.asarray(im)
_, fg, _ = remove_background(im)
grown = ndimage.binary_dilation(fg, iterations=14)
lab, n = ndimage.label(grown)
objs = ndimage.find_objects(lab)
sizes = ndimage.sum(fg, lab, range(1, n + 1))
keep = [i for i in range(n) if sizes[i] > 0.01 * fg.sum()]
boxes = [objs[i] for i in keep]
H = a.shape[0]
boxes.sort(key=lambda s: (round((s[0].start + s[0].stop) / 2 / (H / 4)), s[1].start))
print(len(boxes), "vật")
for nm, s in zip(names, boxes):
    if nm == "-": continue
    y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
    m = 24
    c = a[max(0, y0 - m):y1 + m, max(0, x0 - m):x1 + m].copy()
    sub = lab[max(0, y0 - m):y1 + m, max(0, x0 - m):x1 + m]
    own = lab[s][lab[s] > 0]; idx = np.bincount(own).argmax()
    c[(sub != idx) & (sub != 0)] = (255, 0, 255)   # xoá mảnh vật khác lọt vào khung
    Image.fromarray(c).save(f"work/src_{nm}.png"); print(nm, x1 - x0, y1 - y0)
