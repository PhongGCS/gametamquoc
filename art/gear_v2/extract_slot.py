"""extract_slot.py base.png slot.png out.png -> lớp RGBA = phần khác thân gốc (cả lưới).
- tự dò dịch chuyển nhỏ (±8px) cho khớp nhất theo vùng không-magenta;
- pixel khác nhiều (>48) & không phải magenta → thuộc món đồ; lọc trung vị + lấp lỗ."""
import sys
from PIL import Image, ImageChops, ImageFilter
base, slot, out = sys.argv[1:]
B = Image.open(base).convert('RGB'); S = Image.open(slot).convert('RGB')
small = lambda im: im.resize((im.width // 4, im.height // 4))
bs, ss = small(B), small(S); best = None
for dy in range(-2, 3):
    for dx in range(-2, 3):
        d = ImageChops.difference(bs, ImageChops.offset(ss, dx, dy)).convert('L')
        v = sum(d.histogram()[i] * i for i in range(256))
        if best is None or v < best[0]: best = (v, dx * 4, dy * 4)
S = ImageChops.offset(S, best[1], best[2])
d = ImageChops.difference(B, S).convert('L').point(lambda v: 255 if v > 48 else 0)
sp = S.load(); dp = d.load()
for y in range(S.height):
    for x in range(S.width):
        r, g, b = sp[x, y]
        if r > 180 and b > 180 and g < 110: dp[x, y] = 0
d = d.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
# lấp lỗ kín: vùng trong suốt không nối ra mép ảnh
from collections import deque
W, H = d.size; dp = d.load(); seen = bytearray(W * H); q = deque()
for x in range(W):
    for y in (0, H - 1): q.append((x, y))
for y in range(H):
    for x in (0, W - 1): q.append((x, y))
while q:
    x, y = q.popleft()
    if seen[y * W + x] or dp[x, y]: continue
    seen[y * W + x] = 1
    for nx, ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
        if 0 <= nx < W and 0 <= ny < H and not seen[ny * W + nx]: q.append((nx, ny))
for y in range(H):
    for x in range(W):
        if not dp[x, y] and not seen[y * W + x]: dp[x, y] = 255
o = S.convert('RGBA'); o.putalpha(d); o.save(out)
print(out, 'shift', best[1:])
