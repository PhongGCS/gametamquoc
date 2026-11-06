"""Ghép 3 sheet lên nền cỏ, phóng 2x để xem nhanh: view.py <dir_sheets> <out.png>"""
import sys
from pathlib import Path
from PIL import Image
d = Path(sys.argv[1]); out = []
for dn in ("down", "up", "side"):
    s = Image.open(d / f"mon_ran_dam_lay_{dn}.png")
    g = Image.new("RGBA", s.size, (125, 179, 90, 255))
    for x in range(0, s.width, 128):
        for y in range(0, s.height, 128):
            for yy in (119,):
                for xx in range(x, x + 128, 4):
                    g.putpixel((xx, y + yy), (90, 140, 60, 255))
    g.alpha_composite(s); out.append(g)
W = out[0].width * 3; c = Image.new("RGB", (W + 20, out[0].height), "white")
for i, g in enumerate(out):
    c.paste(g.convert("RGB"), (i * (g.width + 10), 0))
c = c.resize((c.width * 3 // 2, c.height * 3 // 2), Image.NEAREST)
c.save(sys.argv[2])
