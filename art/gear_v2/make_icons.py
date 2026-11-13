"""Icon 128px cho mũ/áo/quần/giày/bao tay/đai: cắt từ lớp hướng trước (out/norm), căn giữa, nền trong suốt.
Áo/quần riêng theo giới → icon_<slot>_<cls>_<g>_p<P>.png; còn lại lấy bản nam (icon dùng chung giới)."""
import glob, os, re
from PIL import Image
os.makedirs('out/icon', exist_ok=True); n = 0
for f in glob.glob('out/norm/*_down.png'):
    m = re.match(r'(helmet|armor|pants|boots|gloves|belt)_(\w+)_(nam|nu)_p(\d)_down\.png', os.path.basename(f))
    if not m: continue
    slot, cls, g, p = m.groups()
    if slot not in ('armor', 'pants') and g == 'nu': continue
    im = Image.open(f).convert('RGBA')
    import numpy as np
    from PIL import ImageFilter
    a = np.asarray(im).copy(); r, g_, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    skin = (r > 200) & (g_ > 150) & (b > 110) & (r - b > 40) & (r - b < 110)
    beige = (abs(r - 217) < 22) & (abs(g_ - 201) < 22) & (abs(b - 163) < 26)  # áo lót / quần lót gốc
    a[..., 3][skin | beige] = 0
    m = Image.fromarray(((a[..., 3] > 120) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(9))
    mm = np.asarray(m) > 0
    # chỉ giữ thành phần lớn
    from collections import deque
    H, W = mm.shape; seen = np.zeros_like(mm); keep = np.zeros_like(mm); comps = []
    for y, x in zip(*np.nonzero(mm)):
        if seen[y, x]: continue
        q = deque([(y, x)]); seen[y, x] = True; c = []
        while q:
            cy, cx = q.popleft(); c.append((cy, cx))
            for ny, nx in ((cy+1,cx),(cy-1,cx),(cy,cx+1),(cy,cx-1)):
                if 0 <= ny < H and 0 <= nx < W and mm[ny, nx] and not seen[ny, nx]: seen[ny, nx] = True; q.append((ny, nx))
        comps.append(c)
    if not comps: continue
    big = max(len(c) for c in comps)
    for c in comps:
        if len(c) >= 0.08 * big:
            for cy, cx in c: keep[cy, cx] = True
    a[..., 3] = np.where(keep, a[..., 3], 0)
    im = Image.fromarray(a); bb = Image.fromarray((keep * 255).astype(np.uint8)).getbbox()
    if not bb: continue
    im = im.crop(bb); s = 112 / max(im.size); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    cv = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); cv.alpha_composite(im, ((128 - im.width) // 2, (128 - im.height) // 2))
    name = f'icon_{slot}_{cls}_{g}_p{p}.png' if slot in ('armor', 'pants') else f'icon_{slot}_{cls}_p{p}.png'
    cv.save(f'out/icon/{name}'); n += 1
print('icon', n)
