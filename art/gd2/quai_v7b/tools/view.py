"""view.py <out.png> <sheet>... : ghép sheet lên nền cỏ để xem nhanh."""
import sys
from PIL import Image
out, fs = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert("RGBA") for f in fs]
W = max(i.width for i in ims); H = sum(i.height for i in ims)
c = Image.new("RGBA", (W, H), (125, 179, 90, 255)); y = 0
for i in ims:
    c.alpha_composite(i, (0, y)); y += i.height
c.save(out)
