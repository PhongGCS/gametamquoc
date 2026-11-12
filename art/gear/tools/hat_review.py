"""
gear/tools/hat_review.py — bảng soát mũ từng bộ (không cần Godot): mỗi hàng = (phẩm, giới), mỗi hướng 2 ô:
đầu trần (giáp + tóc) | đội mũ (giáp + helm), khung idle#0 và khung đi #2, phóng to.
Đường đỏ mảnh = mép trán / gáy / đỉnh đầu trần để so mũ có ôm đầu không.

  uv run --with pillow --with numpy python art/gear/tools/hat_review.py <hệ> [out.png] [phẩm,phẩm…]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
SPR = ROOT / "client/assets/sprites"
CELL, Z = 128, 3
DIRS = ["down", "side", "up"]
cls = sys.argv[1]
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(f"/tmp/hat_review_{cls}.png")
tiers = [int(t) for t in sys.argv[3].split(",")] if len(sys.argv) > 3 else [3, 4, 5, 6]
FRAMES = [(0, 0), (1, 2)]  # (hàng, cột): idle#0, walk#2
CROP = (24, 0, 104, 80)  # phần đầu + vai trong ô 128


def fr(path, r, c):
    p = SPR / path
    if not p.exists():
        return None
    a = np.asarray(Image.open(p).convert("RGBA"))
    return Image.fromarray(a[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL])


def comp(layers):
    im = Image.new("RGBA", (CELL, CELL), (58, 46, 36, 255))
    for l in layers:
        if l is not None:
            im.alpha_composite(l)
    return im


cw, ch = (CROP[2] - CROP[0]) * Z, (CROP[3] - CROP[1]) * Z
rows = [(t, g) for t in tiers for g in ["nam", "nu"]]
W = 70 + len(DIRS) * len(FRAMES) * 2 * (cw + 4)
H = 24 + len(rows) * (ch + 6)
sheet = Image.new("RGBA", (W, H), (30, 24, 20, 255))
dr = ImageDraw.Draw(sheet)
x = 70
for d in DIRS:
    for f in FRAMES:
        for lab in ["tran", "mu"]:
            dr.text((x + 4, 6), f"{d} {'idle' if f == (0, 0) else 'walk'} {lab}", fill=(230, 210, 160))
            x += cw + 4
for ri, (t, g) in enumerate(rows):
    y = 24 + ri * (ch + 6)
    dr.text((6, y + ch // 2 - 6), f"P{t} {g}", fill=(240, 220, 170))
    x = 70
    for d in DIRS:
        sfx = "" if g == "nam" else "_nu"
        for (r, c) in FRAMES:
            arm = fr(f"hero_{cls}_{g}_p{t}_{d}.png", r, c)
            fg = fr(f"hero_{cls}_{g}_p{t}_fg_{d}.png", r, c)
            hair = fr(f"hair_{cls}_{g}_{d}.png", r, c)
            helm = fr(f"helm_{cls}_p{t}{sfx}_{d}.png", r, c)
            hm = np.asarray(hair)[..., 3] > 40 if hair is not None else None
            for layers in ([arm, fg, hair], [arm, fg, helm]):
                im = comp(layers).crop(CROP).resize((cw, ch), Image.NEAREST)
                di = ImageDraw.Draw(im)
                if hm is not None and hm.any():
                    ys, xs = np.nonzero(hm)
                    for xx in (xs.min(), xs.max()):
                        X = (xx - CROP[0]) * Z
                        di.line([(X, 0), (X, ch)], fill=(220, 60, 60, 110))
                    Y = (ys.min() - CROP[1]) * Z
                    di.line([(0, Y), (cw, Y)], fill=(220, 60, 60, 110))
                sheet.alpha_composite(im, (x, y))
                x += cw + 4
sheet.save(out)
print(out, sheet.size)
