"""Phóng to vùng tay (ô @2x, x 100–240, y 70–220) của mọi frame, hàng idle + talk, nhiều NPC.
  python art/npc/tools/zoom_arm.py <sheet_dir> <out.png> <scale> tên..."""
import sys
from pathlib import Path
from PIL import Image
d, out, k = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
X0, Y0, X1, Y1 = 90, 70, 240, 220
w, h = (X1 - X0) * k, (Y1 - Y0) * k
names = sys.argv[4:]
import os
COLS = [4, 5, 6, 7] if os.environ.get("ONLY_TALK") else list(range(8))
o = Image.new("RGB", (w * len(COLS) + (len(COLS) - 1) * 4, h * len(names) + 4 * len(names)), "white")
for r, n in enumerate(names):
    s = Image.open(d / f"npc_{n}_down@2x.png").convert("RGBA")
    for ci, c in enumerate(COLS):
        row, f = divmod(c, 4)
        cell = s.crop((f * 256 + X0, row * 256 + Y0, f * 256 + X1, row * 256 + Y1))
        bg = Image.new("RGBA", cell.size, (125, 179, 90, 255))
        bg.alpha_composite(cell)
        o.paste(bg.resize((w, h), Image.NEAREST).convert("RGB"), (ci * (w + 4), r * (h + 4)))
o.save(out)
