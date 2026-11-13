"""normalize.py -> out/norm/<slot>_<cls>_<g>_p<P>_<dir>.png, cùng khung với out/body2_<g>_<dir>.png.
Khung nguồn (đều là ảnh thân gốc raw/body2_<g>.png 1536x1024 co giãn + dời):
  1536x1024 (out/slot)              : nguyên khung
  1024x384  (out/slot3, out/pham GPT): scale 0.375, lệch x 224
  864x384   (out/pham Meshy)         : scale 0.375, lệch x 144"""
import glob, os, re
from PIL import Image
PAD = 80  # khung chuẩn = sprite thân gốc + 80px mỗi phía (đồ được tràn ra)
MAG = lambda p: p[0] > 180 and p[2] > 180 and p[1] < 110
# hộp sprite từng hướng trong ảnh raw (giống split_grid: ô 512, khối lớn nhất ± pad 8)
BOX = {}
for g in ('nam', 'nu'):
    raw = Image.open(f'raw/body2_{g}.png').convert('RGB')
    for c, d in enumerate(('down', 'side', 'up')):
        sp = Image.open(f'out/body2_{g}_{d}.png'); cell = raw.crop((c * 512, 0, (c + 1) * 512, 1024))
        m = Image.new('L', cell.size, 0); mp = m.load(); cp = cell.load()
        for y in range(cell.height):
            for x in range(cell.width):
                if not MAG(cp[x, y]): mp[x, y] = 255
        bb = m.getbbox(); x0, y0 = c * 512 + bb[0] - 8 - PAD, bb[1] - 8 - PAD
        BOX[g, d] = (x0, y0, x0 + sp.width + 2 * PAD, y0 + sp.height + 2 * PAD)
def to_raw(im):
    if im.size == (1536, 1024): return im
    off = {1024: 224, 864: 144}[im.width]
    w = int(576 / 0.375 * 1)  # 1536
    crop = im.crop((off, 0, off + 576, 384))
    return crop.resize((1536, 1024), Image.LANCZOS)
TIER = {'t00': 1, 't05': 2, 't10': 4}
os.makedirs('out/norm', exist_ok=True); n = 0
srcs = []
for f in glob.glob('out/pham/*.png'):
    m = re.match(r'(helmet|armor|pants|boots|gloves|belt|cape|neck|jade)_(\w+)_(nam|nu)_p(\d)\.png', os.path.basename(f))
    if os.environ.get('ONLY') and not re.search(os.environ['ONLY'], os.path.basename(f)): continue  # chỉ làm lại vài món
    if m: srcs.append((f, m[1], m[2], m[3], int(m[4])))
for f, slot, cls, g, p in srcs:
    R = to_raw(Image.open(f).convert('RGBA'))
    for d in ('down', 'side', 'up'):
        L = R.crop(BOX[g, d]); px = L.load()
        for y in range(L.height):  # khử viền ám magenta
            for x in range(L.width):
                r, gg, bl, al = px[x, y]
                if al and (r + bl) / 2 - gg > 70 and abs(r - bl) < 70 and r > 120: px[x, y] = (0, 0, 0, 0)
        L.save(f'out/norm/{slot}_{cls}_{g}_p{p}_{d}.png'); n += 1
print('đã chuẩn hoá', n, 'lớp')

# thân gốc trong khung chuẩn
for g in ('nam', 'nu'):
    for d in ('down', 'side', 'up'):
        sp = Image.open(f'out/body2_{g}_{d}.png').convert('RGBA')
        cv = Image.new('RGBA', (sp.width + 2 * PAD, sp.height + 2 * PAD), (0, 0, 0, 0)); cv.alpha_composite(sp, (PAD, PAD))
        cv.save(f'out/norm/body_{g}_{d}.png')
