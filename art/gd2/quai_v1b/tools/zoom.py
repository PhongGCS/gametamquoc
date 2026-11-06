"""zoom <out> <sheet>:<row>:<col0>-<col1> ... : cắt ô 128 (hoặc --cw/--ch) và phóng 3x trên nền xanh"""
import sys
from PIL import Image
out = sys.argv[1]; cw, ch = 128, 128
args = [a for a in sys.argv[2:]]
if args and args[0].startswith("--cell="):
    cw, ch = map(int, args.pop(0)[7:].split("x"))
rows = []
for a in args:
    f, r, cs = a.split(":"); c0, c1 = map(int, cs.split("-")); im = Image.open(f).convert("RGBA")
    t = Image.new("RGBA", ((c1 - c0 + 1) * cw, ch), (125, 179, 90, 255))
    for i, c in enumerate(range(c0, c1 + 1)):
        t.alpha_composite(im.crop((c * cw, int(r) * ch, (c + 1) * cw, (int(r) + 1) * ch)), (i * cw, 0))
    rows.append(t)
W = max(t.width for t in rows); c = Image.new("RGBA", (W, ch * len(rows)), (125, 179, 90, 255))
for i, t in enumerate(rows): c.alpha_composite(t, (0, i * ch))
c.resize((c.width * 3, c.height * 3), Image.NEAREST).save(out)
