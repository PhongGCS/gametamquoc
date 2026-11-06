"""Tách nền tấm 3 hướng -> work/rgba/ran_<dir>.png (giữ độ phân giải) + ảnh lưới toạ độ để chọn đường cắt."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import remove_background

B = Path(__file__).resolve().parents[1]
src = Image.open(sys.argv[1])
rgb, fg, bg = remove_background(src)
lab, n = ndimage.label(fg)
sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
big = [i + 1 for i in np.argsort(sz)[::-1][:3]]
objs = sorted(big, key=lambda i: np.nonzero(lab == i)[1].mean())
(B / "work/rgba").mkdir(parents=True, exist_ok=True)
for d, i in zip(("down", "up", "side"), objs):
    m = lab == i
    m = ndimage.binary_fill_holes(m) & fg | m
    ys, xs = np.nonzero(m)
    pad = 60
    y0, y1, x0, x1 = max(0, ys.min() - pad), ys.max() + pad, max(0, xs.min() - pad), xs.max() + pad
    rgba = np.dstack([rgb, (m * 255).astype(np.uint8)])
    canvas = np.zeros((y1 - y0 + 1 + pad, x1 - x0 + 1 + pad, 4), np.uint8)
    crop = rgba[y0:y1 + 1, x0:x1 + 1]
    canvas[:crop.shape[0], :crop.shape[1]] = crop
    Image.fromarray(canvas).save(B / f"work/rgba/ran_{d}.png")
    print(d, "size", canvas.shape[1], canvas.shape[0], "bbox h", ys.max() - ys.min() + 1, "w", xs.max() - xs.min() + 1)
    im = Image.new("RGBA", canvas.shape[1::-1], (255, 255, 255, 255))
    im.alpha_composite(Image.fromarray(canvas))
    dr = ImageDraw.Draw(im)
    for x in range(0, im.width, 25):
        dr.line([(x, 0), (x, im.height)], fill=(0, 120, 255, 255) if x % 100 == 0 else (190, 220, 255, 160), width=1)
        if x % 100 == 0: dr.text((x + 2, 2), str(x), fill=(0, 0, 255, 255))
    for y in range(0, im.height, 25):
        dr.line([(0, y), (im.width, y)], fill=(0, 120, 255, 255) if y % 100 == 0 else (190, 220, 255, 160), width=1)
        if y % 100 == 0: dr.text((2, y + 2), str(y), fill=(0, 0, 255, 255))
    im.convert("RGB").resize((im.width * 2, im.height * 2), Image.NEAREST).save(B / f"work/grid_ran_{d}.png")
