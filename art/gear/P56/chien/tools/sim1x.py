"""sim1x.py <out> <png>... — thu ảnh nguồn về ~1x (cao 1/9.3), phóng 4x nearest trên nền cỏ: soi nhanh tông trước khi render."""
import sys
from PIL import Image
out, ps = sys.argv[1], sys.argv[2:]
ims = []
for p in ps:
    im = Image.open(p).convert("RGBA"); w, h = im.size
    s = im.resize((round(w / 9.3), round(h / 9.3)), Image.LANCZOS)
    bg = Image.new("RGBA", s.size, (125, 179, 90, 255)); bg.alpha_composite(s)
    ims.append(bg.convert("RGB").resize((s.width * 4, s.height * 4), Image.NEAREST))
c = Image.new("RGB", (sum(i.width for i in ims), ims[0].height)); x = 0
for i in ims: c.paste(i, (x, 0)); x += i.width
c.save(out)
