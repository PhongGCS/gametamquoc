"""rowzoom.py <out> <row> <cw> <ch> <sheet>... : 1 hàng của mỗi sheet, phóng 3x, nền cỏ."""
import sys
from PIL import Image
out, row, cw, ch, fs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:]
ims = [Image.open(f).convert("RGBA").crop((0, row * ch, 8 * cw, (row + 1) * ch)) for f in fs]
c = Image.new("RGBA", (8 * cw, ch * len(ims)), (125, 179, 90, 255))
for i, im in enumerate(ims):
    c.alpha_composite(im, (0, i * ch))
c.resize((c.width * 2, c.height * 2), Image.NEAREST).save(out)
