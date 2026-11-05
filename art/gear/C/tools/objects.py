"""
gear/C/tools/objects.py — tìm từng món trên tờ icon AI (AI không giữ đúng lưới 3×3) theo khối vật thể.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/C/tools/objects.py <sheet.png> [...]
In danh sách món theo thứ tự đọc (hàng r, cột c, hộp bao) + lưu ảnh đánh số <sheet>_objs.png để gán tên.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ART = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import remove_background  # noqa: E402

_cache = {}


def find(sheet):
    if sheet in _cache:
        return _cache[sheet]
    rgb, fg, _ = remove_background(Image.open(sheet).convert("RGB"))
    lab, n = ndimage.label(ndimage.binary_dilation(fg, iterations=14))
    boxes = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        m = (lab[sl] == i + 1) & fg[sl]
        if m.sum() < 1500:
            continue
        boxes.append((sl, i + 1))
    # thứ tự đọc: gom hàng theo tâm y
    cy = sorted(((s[0].start + s[0].stop) / 2, k) for k, (s, _) in enumerate(boxes))
    hmed = np.median([s[0].stop - s[0].start for s, _ in boxes])
    rows, cur, last = [], [], None
    for y, k in cy:
        if last is not None and y - last > 0.5 * hmed:
            rows.append(cur)
            cur = []
        cur.append(k)
        last = y
    rows.append(cur)
    out = []
    for r, row in enumerate(rows):
        row.sort(key=lambda k: boxes[k][0][1].start)
        for c, k in enumerate(row):
            out.append((r, c, boxes[k][0], boxes[k][1]))
    _cache[sheet] = (rgb, fg, lab, out)
    return _cache[sheet]


def crop(sheet, r, c):
    rgb, fg, lab, objs = find(sheet)
    for rr, cc, sl, i in objs:
        if (rr, cc) == (r, c):
            m = (lab[sl] == i) & fg[sl]
            a = np.dstack([rgb[sl], (m * 255).astype(np.uint8)])
            ys, xs = np.nonzero(m)
            return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    raise KeyError((sheet, r, c))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        rgb, fg, lab, objs = find(s)
        im = Image.open(s).convert("RGB")
        d = ImageDraw.Draw(im)
        for r, c, sl, _ in objs:
            d.rectangle([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop], outline=(0, 255, 0), width=3)
            d.text((sl[1].start + 4, sl[0].start + 4), f"{r},{c}", fill=(0, 0, 0))
        im.save(Path(s).with_name(Path(s).stem + "_objs.png"))
        print(Path(s).name, len(objs), "món:", [(r, c) for r, c, _, _ in objs])
