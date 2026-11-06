"""FIX56/chien/tools/ba.py <out.png> <before_dir> <after_dir> <hero_file_prefix> <helm_prefix> <cells> [dirs]
Ảnh trước/sau: mỗi hàng 1 ô (hướng, tư thế); cột TRƯỚC | SAU phóng 3x + bản 1x thật, nền cỏ. Ghép giáp + mũ (sheet 1x).
cells: "idle#0:0:0,attack#3:2:3" (tên:hàng:cột); dirs mặc định down,side,up."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
out, B, Af, hero, helm, cells = sys.argv[1:7]
dirs = (sys.argv[7] if len(sys.argv) > 7 else "down,side,up").split(",")
cells = [(c.split(":")[0], int(c.split(":")[1]), int(c.split(":")[2])) for c in cells.split(",")]
GRASS = (125, 179, 90, 255); C, S = 128, 3


def cell(d, dd, r, f):
    im = Image.open(Path(d) / f"{hero}_{dd}.png").convert("RGBA").crop((f * C, r * C, f * C + C, r * C + C))
    hp = Path(d) / f"{helm}_{dd}.png"
    if helm != "-" and hp.exists():
        im.alpha_composite(Image.open(hp).convert("RGBA").crop((f * C, r * C, f * C + C, r * C + C)))
    bg = Image.new("RGBA", (C, C), GRASS); bg.alpha_composite(im); return bg


rows = [(dd, n, r, f) for dd in dirs for n, r, f in cells]
W = 120 + 2 * (C * S + C + 30); H = 30 + len(rows) * (C * S + 10)
o = Image.new("RGBA", (W, H), (240, 236, 226, 255)); dr = ImageDraw.Draw(o)
for k, lab in enumerate(("TRUOC", "SAU")):
    dr.text((120 + k * (C * S + C + 30) + 6, 8), f"{lab} (3x | 1x)", fill=(0, 0, 0))
for i, (dd, n, r, f) in enumerate(rows):
    y = 30 + i * (C * S + 10)
    dr.text((6, y + C * S // 2), f"{dd} {n}", fill=(0, 0, 0))
    for k, d in enumerate((B, Af)):
        c = cell(d, dd, r, f); x = 120 + k * (C * S + C + 30)
        o.paste(c.resize((C * S, C * S), Image.NEAREST), (x, y)); o.paste(c, (x + C * S + 8, y + C * S - C))
o.convert("RGB").save(out); print(out)
