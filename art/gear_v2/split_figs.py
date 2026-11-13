"""split_figs.py out.png g cls p -> dò 21 hình (7 hàng × 3 hướng) theo khối, căn từng hình với thân gốc, tách lớp từng món.
Thân gốc: out/body2_<g>_<dir>.png. Căn = co giãn theo chiều rộng vai/ thân + dời; tìm tốt nhất trên lưới nhỏ."""
import sys
from PIL import Image, ImageChops, ImageFilter
from collections import deque
src, g, cls, p = sys.argv[1:]
SLOTS = ['full', 'helmet', 'armor', 'pants', 'boots', 'gloves', 'belt']; DIRS = ['down', 'side', 'up']
im = Image.open(src).convert('RGB'); W, H = im.size; px = im.load()
mag = lambda c: c[0] > 170 and c[2] > 170 and c[1] < 120
# mặt nạ + tìm khối (thu nhỏ 1/4 cho nhanh)
s = 4; sw, sh = W // s, H // s; sm = im.resize((sw, sh), Image.NEAREST).load()
fg = [[not mag(sm[x, y]) for x in range(sw)] for y in range(sh)]
seen = [[False] * sw for _ in range(sh)]; blobs = []
for y in range(sh):
    for x in range(sw):
        if fg[y][x] and not seen[y][x]:
            q = deque([(x, y)]); seen[y][x] = True; x0 = x1 = x; y0 = y1 = y; n = 0
            while q:
                cx, cy = q.popleft(); n += 1
                x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
                for nx, ny in ((cx+1,cy),(cx-1,cy),(cx,cy+1),(cx,cy-1)):
                    if 0 <= nx < sw and 0 <= ny < sh and fg[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True; q.append((nx, ny))
            if n > 60: blobs.append((x0*s, y0*s, (x1+1)*s, (y1+1)*s))
blobs.sort(key=lambda b: (b[1] + b[3]) / 2)
rows = []
for b in blobs:
    cy = (b[1] + b[3]) / 2
    if rows and abs(cy - rows[-1][0]) < 40: rows[-1][1].append(b); rows[-1][0] = (rows[-1][0] + cy) / 2
    else: rows.append([cy, [b]])
rows = [sorted(r[1], key=lambda b: b[0]) for r in rows]
print('rows', [len(r) for r in rows])
if len(rows) != 7 or any(len(r) != 3 for r in rows): sys.exit('KHÔNG đủ 7×3 hình — kiểm tay')
def key(img):
    a = Image.new('L', img.size, 0); ap = a.load(); ip = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if not mag(ip[x, y]): ap[x, y] = 255
    return a
for c, d in enumerate(DIRS):
    base = Image.open(f'out/body2_{g}_{d}.png').convert('RGBA')
    bb = base.getbbox(); base = base.crop(bb)
    for r, slot in enumerate(SLOTS):
        x0, y0, x1, y1 = rows[r][c]
        fig = im.crop((x0, y0, x1, y1))
        if slot == 'full':
            f = fig.convert('RGBA'); f.putalpha(key(fig)); f.save(f'out/pham/full_{cls}_{g}_p{p}_{d}.png'); continue
        # dùng hàng gần thân gốc nhất để căn: chiều rộng thân gốc ↔ chiều rộng hình (đồ có thể nhô ra) → tìm tỉ lệ + dời tốt nhất
        best = None
        for sc in [x / 100 for x in range(80, 121, 2)]:
            tw, th = int(base.width * sc), int(base.height * sc)
            bs = base.resize((tw, th), Image.LANCZOS)
            for dy in range(-12, 13, 3):
                for dx in range(-12, 13, 3):
                    ox = (x0 + x1) // 2 - tw // 2 + dx; oy = y1 - th + dy
                    cmp = Image.new('RGB', (tw, th), (255, 0, 255)); cmp.paste(bs, (0, 0), bs)
                    reg = im.crop((ox, oy, ox + tw, oy + th))
                    v = sum(i * n for i, n in enumerate(ImageChops.difference(cmp, reg).convert('L').histogram()))
                    if best is None or v < best[0]: best = (v, sc, ox, oy, cmp, reg)
        _, sc, ox, oy, cmp, reg = best
        dm = ImageChops.difference(cmp, reg).convert('L').point(lambda v: 255 if v > 48 else 0)
        rk = key(reg); dm = ImageChops.multiply(dm, rk)
        dm = dm.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
        # lớp đưa về khung thân gốc (kích thước thân gốc gốc)
        lay = reg.convert('RGBA'); lay.putalpha(dm); lay = lay.resize(base.size, Image.LANCZOS)
        full = Image.new('RGBA', Image.open(f'out/body2_{g}_{d}.png').size, (0, 0, 0, 0)); full.alpha_composite(lay, (bb[0], bb[1]))
        full.save(f'out/pham/{slot}_{cls}_{g}_p{p}_{d}.png')
print('split ok', cls, g, p)
