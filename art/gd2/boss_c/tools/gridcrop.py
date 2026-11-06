"""Cắt vùng ảnh lưới để soi: python gridcrop.py <grid.png> x0 y0 x1 y1 <out> [scale]"""
import sys
from PIL import Image
im = Image.open(sys.argv[1]); x0, y0, x1, y1 = map(int, sys.argv[2:6]); s = float(sys.argv[7]) if len(sys.argv) > 7 else 1.5
im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * s), int((y1 - y0) * s))).save(sys.argv[6])
