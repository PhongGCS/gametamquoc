"""Tách nền ảnh rig (giữ nguyên độ phân giải) + ảnh lưới toạ độ để chọn đường cắt bộ phận."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import remove_background

for src in sys.argv[1:]:
    p = Path(src)
    rgb, fg, bg = remove_background(Image.open(p))
    ys, xs = np.nonzero(fg)
    print(p.name, "bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max(), "cao", ys.max() - ys.min() + 1)
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    out = Path(__file__).resolve().parents[1] / "work/rgba" / p.name
    Image.fromarray(rgba).save(out)
    im = Image.new("RGBA", rgba.shape[1::-1], (255, 255, 255, 255))
    im.alpha_composite(Image.fromarray(rgba))
    d = ImageDraw.Draw(im)
    for x in range(0, im.width, 50):
        d.line([(x, 0), (x, im.height)], fill=(0, 160, 255, 255) if x % 100 == 0 else (180, 220, 255, 255), width=1)
        if x % 100 == 0: d.text((x + 2, 2), str(x), fill=(0, 0, 255, 255))
    for y in range(0, im.height, 50):
        d.line([(0, y), (im.width, y)], fill=(0, 160, 255, 255) if y % 100 == 0 else (180, 220, 255, 255), width=1)
        if y % 100 == 0: d.text((2, y + 2), str(y), fill=(0, 0, 255, 255))
    im.convert("RGB").save(Path(__file__).resolve().parents[1] / "work" / ("grid_" + p.name))
