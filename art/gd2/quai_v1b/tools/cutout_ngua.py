"""Tách nền ảnh rig ngựa (giữ độ phân giải) + ảnh lưới toạ độ để chọn đường cắt bộ phận.
  python art/mount/tools/cutout.py <raw.png> <out_name> [xoá: x0,y0,x1,y1 ...]
Vùng xoá (đa giác "x,y;x,y;...") dùng bỏ chi tiết thừa (bàn đạp yên...)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
M = Path(__file__).resolve().parents[1]; MM = M.parents[1] / "mount"
sys.path.insert(0, str(MM.parent / "tools"))
from process_sprite import remove_background  # noqa: E402

src, name = Path(sys.argv[1]), sys.argv[2]
rgb, fg, bg = remove_background(Image.open(src))
for r in sys.argv[3:]:   # đa giác "x,y;x,y;..."
    pts = [tuple(map(int, q.split(","))) for q in r.split(";")]
    m = Image.new("L", fg.shape[::-1], 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    fg &= ~(np.asarray(m) > 0)
# chỉ giữ mảng lớn nhất (mẩu vụn sau khi xoá)
lab, n = ndimage.label(fg)
if n > 1:
    sz = ndimage.sum(fg, lab, range(1, n + 1))
    fg = lab == (int(np.argmax(sz)) + 1)
ys, xs = np.nonzero(fg)
print(name, "bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max(), "cao", ys.max() - ys.min() + 1)
rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
(M / "work/rgba").mkdir(parents=True, exist_ok=True)
Image.fromarray(rgba).save(M / "work/rgba" / f"{name}.png")
im = Image.new("RGBA", rgba.shape[1::-1], (255, 255, 255, 255))
im.alpha_composite(Image.fromarray(rgba))
d = ImageDraw.Draw(im)
for x in range(0, im.width, 50):
    d.line([(x, 0), (x, im.height)], fill=(0, 160, 255, 255) if x % 100 == 0 else (180, 220, 255, 255), width=1)
    if x % 100 == 0: d.text((x + 2, 2), str(x), fill=(0, 0, 255, 255))
for y in range(0, im.height, 50):
    d.line([(0, y), (im.width, y)], fill=(0, 160, 255, 255) if y % 100 == 0 else (180, 220, 255, 255), width=1)
    if y % 100 == 0: d.text((2, y + 2), str(y), fill=(0, 0, 255, 255))
im.convert("RGB").save(M / "work" / f"grid_{name}.png")
