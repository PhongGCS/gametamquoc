"""Ảnh duyệt gộp đợt 2: 6 hero × (P4 | P5 | P6) × 3 hướng, idle#0, sheet + mũ + vũ khí (grip theo hand_anchor) + áo choàng; nền cỏ, phóng 3x, kèm 1x."""
import json, os
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 14)
S = '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/client/assets/sprites/'
OUT = os.path.join(os.path.dirname(__file__), 'preview_p4p5p6_all.png')
HEROES = [('chien','nam'),('chien','nu'),('muu','nam'),('muu','nu'),('cung','nam'),('cung','nu')]
DIRS = ['down','side','up']; TIERS = [4,5,6]; GRASS = (125,179,90,255); Z = 3; C = 128
def load(n):
    p = S + n + '.png'
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None
def cell(img, r=0, c=0):
    return img.crop((c*C, r*C, c*C+C, r*C+C))
def frame(k, g, t, d):
    sh = load(f'hero_{k}_{g}_p{t}_{d}')
    if sh is None: return None
    base = Image.new('RGBA', (C, C), (0,0,0,0))
    cape = load(f'cape_p{t}_{d}')
    anchor = json.load(open(S + 'cape_anchor.json')) if cape else None
    def put_cape():
        try:
            a = anchor['heroes'][f'{k}_{g}'][d]['idle'][0]; ia = anchor['image']['anchor'][d]
            base.alpha_composite(cape, (int(round(a['x'] - ia[0])), int(round(a['y'] - ia[1]))))
        except Exception:
            pass
    if cape and d != 'up': put_cape()
    base.alpha_composite(cell(sh))
    if cape and d == 'up': put_cape()
    helm = load(f'helm_{k}_p{t}_{d}' if g == 'nam' else f'helm_{k}_p{t}_nu_{d}')
    if helm: base.alpha_composite(cell(helm))
    return base
labels = []
W = len(TIERS) * len(DIRS) * C * Z // 2 + 200
rows = []
for k, g in HEROES:
    row = Image.new('RGBA', (len(DIRS) * len(TIERS) * (C*Z//2 + 8) + 160, C*Z//2 + 50), (240,234,220,255))
    dr = ImageDraw.Draw(row); dr.text((6, 6), f'{k}_{g}', fill=(40,30,20,255), font=FONT)
    x = 160
    for d in DIRS:
        for t in TIERS:
            f = frame(k, g, t, d)
            tile = Image.new('RGBA', (C*Z//2, C*Z//2), GRASS)
            if f is not None:
                big = f.crop((16, 8, 112, 120)).resize((96*Z//2*1, 112*Z//2), Image.NEAREST)
                tile.alpha_composite(big, ((C*Z//2 - big.width)//2, (C*Z//2 - big.height)//2))
                small = f.crop((16, 8, 112, 120)); tile.alpha_composite(small, (2, 2)) if False else None
            else:
                ImageDraw.Draw(tile).text((10, 10), 'THIẾU', fill=(200,0,0,255), font=FONT)
            row.alpha_composite(tile, (x, 30)); dr.text((x+4, 14), f'P{t} {d}', fill=(40,30,20,255), font=FONT)
            x += C*Z//2 + 8
        x += 12
    rows.append(row)
H = sum(r.height for r in rows); Wm = max(r.width for r in rows)
out = Image.new('RGBA', (Wm, H + 30), (240,234,220,255))
ImageDraw.Draw(out).text((6, 8), 'Đợt 2 — P4 Tinh Cương | P5 Long Văn | P6 Thiên Tướng · idle#0 · giáp + mũ + áo choàng · phóng 1,5x', fill=(40,30,20,255), font=FONT)
y = 30
for r in rows: out.alpha_composite(r, (0, y)); y += r.height
out.convert('RGB').save(OUT); print(OUT, out.size)
