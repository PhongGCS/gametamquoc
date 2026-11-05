"""Ghép sheet lên nền cỏ + khung ô để xem nhanh. python contact.py <sheet.png> <out.png> [scale]"""
import sys
from PIL import Image, ImageDraw
sh = Image.open(sys.argv[1]).convert("RGBA"); k = float(sys.argv[3]) if len(sys.argv) > 3 else 1
bg = Image.new("RGBA", sh.size, (125, 179, 90, 255)); bg.alpha_composite(sh)
d = ImageDraw.Draw(bg); C = 256 if sh.width == 2048 else 512
for x in range(0, sh.width, C): d.line([(x, 0), (x, sh.height)], fill=(0, 0, 0, 255))
for y in range(0, sh.height, C): d.line([(0, y), (sh.width, y)], fill=(0, 0, 0, 255))
bg = bg.convert("RGB"); bg.resize((int(bg.width * k), int(bg.height * k))).save(sys.argv[2])
