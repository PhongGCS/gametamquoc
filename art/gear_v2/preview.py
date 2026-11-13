"""preview.py cls -> preview_<cls>_full.png + preview_<cls>_mix.png từ out/norm (khung chuẩn)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
cls = sys.argv[1]; LBL = {'chien': 'Mãnh Tướng', 'muu': 'Quân Sư', 'cung': 'Thần Xạ'}[cls]
S = ['pants', 'boots', 'armor', 'belt', 'gloves', 'helmet']; D = ['down', 'side', 'up']
NAMES = ['P1 Bố Y', 'P2 Bì Giáp', 'P3 Thiết Giáp', 'P4 Tinh Cương', 'P5 Long Văn', 'P6 Thiên Tướng']
F = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 28); f2 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 18)
SC = 0.42
def fig(g, ps):
    out = []
    for d in D:
        body = Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'); B = Image.new('RGBA', body.size, (0, 0, 0, 0))
        P = dict(zip(S, ps)); cp = P.get('pants')
        L = lambda s, c, p: f'out/norm/{s}_{c}_{g}_p{p}_{d}.png'
        order = ([] if d == 'up' else [('cape', 'x')]) + [('body', None), ('pants', cls), ('boots', cls), ('armor', cls), ('belt', cls), ('jade', 'x'), ('neck', 'x'), ('gloves', cls), ('helmet', cls)] + ([('cape', 'x')] if d == 'up' else [])
        for s, c in order:
            if s == 'body': B.alpha_composite(body); continue
            p = P.get(s, P.get('armor'))
            f = L(s, c, p)
            if os.path.exists(f): B.alpha_composite(Image.open(f))
        out.append(B.resize((int(B.width * SC), int(B.height * SC)), Image.LANCZOS))
    h = max(i.height for i in out); cv = Image.new('RGBA', (sum(i.width for i in out) + 60, h + 20), (236, 229, 214, 255)); x = 20
    for i in out: cv.alpha_composite(i, (x, h - i.height + 10)); x += i.width + 10
    return cv.convert('RGB')
def sheet(rows, title, out):
    w = max(r[1].width + r[2].width for r in rows) + 80; H = sum(max(r[1].height, r[2].height) + 50 for r in rows) + 60
    cv = Image.new('RGB', (w, H), (250, 247, 240)); d = ImageDraw.Draw(cv); d.text((30, 15), title, fill=(60, 40, 20), font=F); y = 60
    for t, a, b in rows:
        d.text((30, y), t, fill=(60, 40, 20), font=f2); cv.paste(a, (30, y + 26)); cv.paste(b, (50 + a.width, y + 26)); y += max(a.height, b.height) + 50
    cv.save(out)
sheet([(f'{NAMES[p-1]}   (trái: Nam · phải: Nữ)', fig('nam', [p]*6), fig('nu', [p]*6)) for p in range(1, 7)], f'{LBL} — đủ bộ P1–P6', f'preview_{cls}_full.png')
mix = [[5, 6, 2, 4, 1, 3], [1, 4, 6, 2, 5, 3], [3, 3, 5, 5, 5, 1], [2, 2, 3, 3, 4, 6]]
sheet([(f'quần P{a[0]} giày P{a[1]} áo P{a[2]} đai P{a[3]} bao tay P{a[4]} mũ P{a[5]}  |  quần P{b[0]} giày P{b[1]} áo P{b[2]} đai P{b[3]} bao tay P{b[4]} mũ P{b[5]}', fig('nam', a), fig('nu', b)) for a, b in [(mix[0], mix[1]), (mix[2], mix[3])]], f'{LBL} — phối lẫn (trái Nam, phải Nữ)', f'preview_{cls}_mix.png')
print('ok')
