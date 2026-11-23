"""Khung render (work/fr/<id>) → sheet đúng định dạng client (work/sheets/mon_<id>_<dir>.png) + ép phong cách 2D.
Khung hình: MỘT tỉ lệ cho cả sheet = min(khớp chiều cao sheet cũ [hàng idle+walk], vừa mọi khung mọi hàng với lề ≥2 px sau viền);
chân (đáy idle khung 0) trùng đường chân sheet cũ từng hướng. python assemble.py <mon_id> [--no-style]"""
import json, sys
import numpy as np
from PIL import Image, ImageFilter
R = '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc'
W = R + '/art/v3/work'
SPR = R + '/client/assets/sprites'
OL = np.array([0x2A, 0x1A, 0x12], np.float32)
DIRS = ['down', 'side', 'up']
FIT_MARGIN = 4   # px trước khi thêm viền ngoài 1 px + lan lọc 1 px → còn ≥ 2 px

def rgb2lab(c):
    c = c / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def old_palette(old, cell, k=40):
    px = []
    for d in DIRS:
        a = np.array(Image.open(f'{SPR}/{old}_{d}.png').convert('RGBA'))[: cell[1] * 2]
        m = a[:, :, 3] > 200
        px.append(a[m][:, :3].astype(np.float32))
    px = np.concatenate(px)
    rng = np.random.default_rng(0)
    px = px[rng.choice(len(px), min(len(px), 20000), replace=False)]
    lab = rgb2lab(px)
    cen = lab[rng.choice(len(lab), k, replace=False)]
    for _ in range(15):
        lbl = ((lab[:, None] - cen[None]) ** 2).sum(-1).argmin(1)
        for i in range(k):
            if (lbl == i).any():
                cen[i] = lab[lbl == i].mean(0)
    rgbc = np.array([px[lbl == i].mean(0) if (lbl == i).any() else [0, 0, 0] for i in range(k)])
    return cen, rgbc

def bbox(a):
    m = a[:, :, 3] > 127
    ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None

def main(mid, style=True):
    job = json.load(open(f'{W}/godot/jobs/{mid}.json'))
    FR = f'{W}/fr/{mid}'
    meta = json.load(open(FR + '/meta.json'))
    cw, ch = job['cell']
    piv = np.array(job['pivot'] or [cw / 2, ch - 8], float)
    rows = job['rows_spec']
    cols = max(n for _, n in rows)
    org = np.array(meta['origin_px'], float)
    old = 'mon_' + mid
    frames = {d: {row: [np.array(Image.open(f'{FR}/{row}_{d}_{f}.png')) for f in range(n)] for row, n in rows} for d in DIRS}
    nb = {d: {row: [bbox(a) for a in frames[d][row]] for row, n in rows} for d in DIRS}
    olds = {d: np.array(Image.open(f'{SPR}/{old}_{d}.png').convert('RGBA')) for d in DIRS}
    def old_cell(d, r, f):
        return olds[d][r * ch:(r + 1) * ch, f * cw:(f + 1) * cw]
    ob = {d: {row: [bbox(old_cell(d, r, f)) for f in range(n)] for r, (row, n) in enumerate(rows)} for d in DIRS}
    # 1) tỉ lệ khớp chiều cao (hàng đứng: idle + walk)
    ratios = []
    for d in DIRS:
        ho = [b[3] - b[1] + 1 for row in ('idle', 'walk') for b in ob[d][row] if b]
        hn = [b[3] - b[1] + 1 for row in ('idle', 'walk') for b in nb[d][row] if b]
        ratios.append(np.median(ho) / np.median(hn))
    S_h = float(np.median(ratios))
    # 2) giảm tới khi mọi khung vừa ô với lề; chân theo đường chân cũ (đáy idle 0)
    S = S_h
    for _ in range(80):
        ok, dys, worst, lifts = True, {}, [], {}
        for d in DIRS:
            b0 = nb[d]['idle'][0]
            dy = ob[d]['idle'][0][3] - ((b0[3] - org[1]) * S + piv[1])
            dys[d] = float(dy)
            for row, n in rows:
                for f, b in enumerate(nb[d][row]):
                    if b is None:
                        continue
                    x0 = (b[0] - org[0]) * S + piv[0]; x1 = (b[2] - org[0]) * S + piv[0]
                    y0 = (b[1] - org[1]) * S + piv[1] + dy; y1 = (b[3] - org[1]) * S + piv[1] + dy
                    # khung nằm / lao về phía camera rơi dưới đường chân: nâng riêng khung đó lên cho đáy chạm lề dưới
                    up = max(0.0, y1 - (ch - 1 - FIT_MARGIN))
                    lifts[(d, row, f)] = up
                    if x0 < FIT_MARGIN or y0 - up < FIT_MARGIN or x1 > cw - 1 - FIT_MARGIN:
                        ok = False
                        worst.append(f'{row}_{d}_{f}')
        if ok:
            break
        S *= 0.99
    pal = old_palette(old, (cw, ch)) if style else None

    def cell(img, dy):
        P = 1024
        big = Image.new('RGBA', (img.width + 2 * P, img.height + 2 * P), (0, 0, 0, 0))
        big.paste(img, (P, P))
        x0, y0 = org - (piv + np.array([0.0, dy])) / S + P
        im = big.convert('RGBa').resize((cw, ch), Image.LANCZOS, box=(x0, y0, x0 + cw / S, y0 + ch / S)).convert('RGBA')
        if style:
            rgb = im.convert('RGB').filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=1))
            im = Image.merge('RGBA', (*rgb.split(), im.split()[3]))
        a = np.array(im).astype(np.float32)
        al = a[:, :, 3] >= 110
        a[:, :, 3] = np.where(al, 255, 0)
        if style:
            lab = rgb2lab(a[:, :, :3]); cen, rgbc = pal
            d2 = ((lab[:, :, None, :] - cen[None, None]) ** 2).sum(-1)
            idx = d2.argmin(-1); dist = np.sqrt(d2.min(-1))
            w = 0.7 * np.clip(1.4 - dist / 25.0, 0, 1)[..., None]
            a[:, :, :3] = a[:, :, :3] * (1 - w) + rgbc[idx] * w
        p = np.pad(al, 1)
        edge = al & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
        a[edge, :3] = OL
        p8 = np.pad(al, 1)
        grow = ~al & (p8[:-2, 1:-1] | p8[2:, 1:-1] | p8[1:-1, :-2] | p8[1:-1, 2:] | p8[:-2, :-2] | p8[:-2, 2:] | p8[2:, :-2] | p8[2:, 2:])
        a[grow, :3] = OL; a[grow, 3] = 255
        al = al | grow
        a[~al] = 0
        return Image.fromarray(a.clip(0, 255).astype(np.uint8))

    out = {}
    suffix = '' if style else '_raw'
    for d in DIRS:
        oh, ow = olds[d].shape[:2]
        sheet = Image.new('RGBA', (ow, oh), (0, 0, 0, 0))
        for r, (row, n) in enumerate(rows):
            for f in range(n):
                sheet.alpha_composite(cell(Image.fromarray(frames[d][row][f]), dys[d] - lifts.get((d, row, f), 0.0)), (f * cw, r * ch))
        p = f'{W}/sheets/{old}{suffix}_{d}.png'
        sheet.save(p)
        out[d] = p
    info = {'lifted_frames': {f'{k[1]}_{k[0]}_{k[2]}': round(v, 1) for k, v in lifts.items() if v > 0}, 'scale': S, 'scale_height_match': S_h, 'shrink_for_fit': round(S / S_h, 3), 'baseline_dy': dys, 'fit_ok': ok,
            'still_touching': worst[:10], 'sheets': out, 'style': style}
    json.dump(info, open(f'{W}/sheets/{old}{suffix}_meta.json', 'w'), indent=1)
    print(mid, f'S={S:.4f} (height-match {S_h:.4f}, shrink {S / S_h:.3f}) fit_ok={ok}', 'touch:', worst[:4])

if __name__ == '__main__':
    main(sys.argv[1], '--no-style' not in sys.argv)
