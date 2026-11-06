"""rows.py <sheets_dir> <out.png> <dir:row>... — phóng 3x các hàng chọn trên nền cỏ."""
import sys
from pathlib import Path
from PIL import Image
d = Path(sys.argv[1]); sel = sys.argv[3:]
R = {"idle": 0, "walk": 1, "attack": 2, "hurt": 3, "die": 4}
c = Image.new("RGB", (768 * 3, 128 * 3 * len(sel)), (125, 179, 90))
for i, s in enumerate(sel):
    dn, row = s.split(":")
    sh = Image.open(d / f"mon_ran_dam_lay_{dn}.png").crop((0, R[row] * 128, 768, R[row] * 128 + 128))
    g = Image.new("RGBA", sh.size, (125, 179, 90, 255))
    for x in range(0, 768, 2): g.putpixel((x, 119), (70, 110, 50, 255))
    for x in range(0, 768, 128):
        for y in range(128): g.putpixel((x, y), (100, 150, 70, 255))
    g.alpha_composite(sh)
    c.paste(g.convert("RGB").resize((768 * 3, 384), Image.NEAREST), (0, i * 384))
c.save(sys.argv[2])
