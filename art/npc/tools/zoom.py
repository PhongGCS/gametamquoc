"""Ghép sheet @2x (idle + talk) của các NPC, phóng to, nền xanh để soi khuỷu.
  python art/npc/tools/zoom.py <sheet_dir> <out.png> <scale> tên..."""
import sys
from pathlib import Path
from PIL import Image
d, out, k = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3])
ims = []
for n in sys.argv[4:]:
    s = Image.open(d / f"npc_{n}_down@2x.png").convert("RGBA")
    s = s.crop((0, 0, s.width, s.height))
    bg = Image.new("RGBA", s.size, (125, 179, 90, 255))
    bg.alpha_composite(s)
    ims.append(bg.resize((int(s.width * k), int(s.height * k)), Image.NEAREST))
W = max(i.width for i in ims)
o = Image.new("RGB", (W, sum(i.height for i in ims)), "white")
y = 0
for i in ims:
    o.paste(i.convert("RGB"), (0, y)); y += i.height
o.save(out)
