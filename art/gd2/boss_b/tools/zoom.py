"""Ghép vài ô @2x thành 1 dải để soi: python zoom.py <sheet@2x> <out> col,row col,row ..."""
import sys
from PIL import Image, ImageDraw
sh = Image.open(sys.argv[1]).convert("RGBA"); cells = [tuple(map(int, a.split(","))) for a in sys.argv[3:]]
bg = Image.new("RGBA", (512 * len(cells), 512), (125, 179, 90, 255)); d = ImageDraw.Draw(bg)
for i, (c, r) in enumerate(cells):
    bg.alpha_composite(sh.crop((c * 512, r * 512, c * 512 + 512, r * 512 + 512)), (i * 512, 0))
    d.rectangle([i * 512, 0, i * 512 + 511, 511], outline=(0, 0, 0, 255))
bg.convert("RGB").save(sys.argv[2])
