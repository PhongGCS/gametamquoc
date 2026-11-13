"""extract_hair.py grid.png outdir prefix name1..name4 -> lớp tóc RGBA cho lưới 3 cột (down/side/up) × 4 hàng.
Tóc vẽ màu xám trung tính: lấy pixel xám (bão hoà thấp) + viền tối kề vùng xám (nở 4px)."""
import sys
from PIL import Image, ImageFilter
src, outdir, prefix, *names = sys.argv[1:]
im = Image.open(src).convert('RGB'); W, H = im.size; px = im.load()
m = Image.new('L', im.size, 0); mp = m.load()
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]; mx, mn = max(r, g, b), min(r, g, b)
        if mx - mn < 18 and 45 < mx < 245: mp[x, y] = 255
m = m.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))  # lấp lỗ highlight
grow = m.filter(ImageFilter.MaxFilter(9)); gp = grow.load()
for y in range(H):
    for x in range(W):
        if gp[x, y] and not mp[x, y]:
            r, g, b = px[x, y]
            if max(r, g, b) < 90: mp[x, y] = 255        # viền nâu đậm sát tóc
rgba = im.convert('RGBA'); rgba.putalpha(m)
cw, ch = W // 3, H // 4
for r, n in enumerate(names):
    for c, d in enumerate(['down', 'side', 'up']):
        cell = rgba.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
        cell.save(f'{outdir}/{prefix}_{n}_{d}.png')
print('ok', src)
