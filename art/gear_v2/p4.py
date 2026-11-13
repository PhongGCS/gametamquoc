"""p4.py refA g            -> raw/p4/refA_<g>.png  (4 hàng thân gốc)
p4.py refB g cls p        -> raw/p4/refB_<cls>_<g>_p<p>.png (hàng 1 = đủ bộ lấy từ ảnh A, 3 hàng thân gốc)
p4.py split g cls p A|B   -> tách lớp theo hàng cố định (extract_slot dò lệch nhỏ)"""
import sys, subprocess
from PIL import Image
import os
W, H, R = int(os.environ.get("PW", 1024)), 1536, 4; RH = H // R
TAG = os.environ.get("TAG", "")
SL = {'A': ['helmet', 'armor', 'pants'], 'B': ['boots', 'gloves', 'belt'], 'H': ['helmet'], 'C': ['cape', 'neck', 'jade']}
def body_strip(g):
    im = Image.open(f'raw/body2_{g}.png').convert('RGB'); s = min(W / im.width, RH / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    cv = Image.new('RGB', (W, RH), (255, 0, 255)); cv.paste(im, ((W - im.width) // 2, (RH - im.height) // 2)); return cv
cmd, g, *r = sys.argv[1:]
if cmd == 'refA':
    cv = Image.new('RGB', (W, H)); [cv.paste(body_strip(g), (0, i * RH)) for i in range(R)]; cv.save(f'raw/p4/refA{TAG}_{g}.png')
elif cmd == 'refB':
    cls, p = r; A = Image.open(f'raw/p4/{cls}_{g}_p{p}_A.png').convert('RGB').resize((W, H))
    cv = Image.new('RGB', (W, H)); cv.paste(A.crop((0, 0, W, RH)), (0, 0)); [cv.paste(body_strip(g), (0, i * RH)) for i in range(1, R)]
    cv.save(f'raw/p4/refB_{cls}_{g}_p{p}.png')
else:
    cls, p, ab = r; name = f'{cls}_{g}_p{p}'
    out = Image.open(f'raw/p4/{name}_{ab}.png').convert('RGB').resize((W, H))
    import numpy as np
    a = np.asarray(out).astype(int); fg = ~((a[..., 0] > 170) & (a[..., 2] > 170) & (a[..., 1] < 120))
    prof = fg.sum(1) > 3; bands = []; y = 0
    while y < H:
        if prof[y]:
            y0 = y
            while y < H and prof[y]: y += 1
            bands.append((y0, y))
        y += 1
    bands = sorted(sorted(bands, key=lambda b: b[1] - b[0], reverse=True)[:R])
    if len(bands) != R: sys.exit(f'chỉ thấy {len(bands)} hàng')
    def row_strip(i):  # dải 1024 x (cao hàng + đệm), nền magenta, đặt giữa để khớp dải thân gốc 384
        y0, y1 = bands[i]; cv = Image.new('RGB', (W, max(RH, y1 - y0 + 20)), (255, 0, 255))
        cv.paste(out.crop((0, y0, W, y1)), (0, (cv.height - (y1 - y0)) // 2)); return cv
    base = Image.open(f'raw/p4/refA{TAG}_{g}.png').convert('RGB')
    # tỉ lệ cả ảnh = chiều cao hàng (không mũ) / chiều cao thân gốc
    bb = np.asarray(base.crop((0, RH, W, 2 * RH))).astype(int); bfgr = ~((bb[..., 0] > 170) & (bb[..., 2] > 170) & (bb[..., 1] < 120))
    by = np.where(bfgr.any(1))[0]; bh = by[-1] - by[0]
    rows_nohat = [2, 3] if ab in ('A', 'H') else [1, 2, 3]
    import os
    os.environ['SCALE'] = str(round(float(np.median([(bands[i][1] - bands[i][0]) / bh for i in rows_nohat])), 3))
    if ab == 'A': row_strip(0).save(f'out/pham/full_{name}.png')
    for i, s in enumerate(SL[ab], 1):
        box = (0, i * RH, W, (i + 1) * RH); b, o = f'raw/p4/_b_{g}_{name}_{ab}_{s}.png', f'raw/p4/_o_{s}_{name}.png'
        base.crop(box).save(b); row_strip(i).save(o)
        subprocess.run(['python', 'extract_fig.py', b, o, f'out/pham/{s}_{name}.png'] + ([s] if ab in ('A', 'H') and s in ('helmet', 'armor') else ['body']), check=True, capture_output=True, env=os.environ)
    print('split ok', name, ab)
