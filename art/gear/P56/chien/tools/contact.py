"""contact.py <out> <img>... — ghép ảnh thành 1 hàng (cao 600) để soi."""
import sys
from PIL import Image
out, ims = sys.argv[1], [Image.open(p).convert("RGB") for p in sys.argv[2:]]
ims = [i.resize((int(i.width * 600 / i.height), 600)) for i in ims]
W = sum(i.width for i in ims); c = Image.new("RGB", (W, 600), "white"); x = 0
for i in ims: c.paste(i, (x, 0)); x += i.width
c.save(out)
