"""muse_place_acc.py: phụ kiện Muse vẽ riêng (raw/muse/<key>.png, nền magenta) → out/norm/<name>_<dir>.png, đặt theo mốc thân gốc
(out/norm/body_<g>_<dir>.png) — không so với thân → không dính nét viền tay / thân.
 gloves: ảnh 2 ống bao tay đứng → mỗi ống đặt lên cẳng tay (đa giác tay make_spec.ARM_FIX / tay gần rig gốc ở hướng nghiêng),
         dọc theo trục cẳng tay, ngay trên cổ tay, nằm trọn trong đa giác tay → đi theo xương tay.
 belt / neck: ảnh 3 hướng (trước / nghiêng phải / sau) → đặt quanh eo / cổ.  jade: 1 mặt dây → treo bên hông.
Dùng: python muse_place_acc.py raw/muse/gloves_chien_p1.png gloves_chien_nam_p1"""
import argparse, json, re, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('name')
ap.add_argument('--out', default='out/norm')
a = ap.parse_args()
g = 'nu' if '_nu_' in a.name else 'nam'
slot = a.name.split('_')[0]
XF = json.load(open('raw/rig_xf.json' if g == 'nam' else 'raw/rig_xf_nunam.json'))
_s = open('make_spec.py').read(); _i = _s.index('ARM_FIX = {'); _ns = {}; exec(_s[_i:_s.index('\n}\n', _i) + 3], _ns)
ARM_FIX = _ns['ARM_FIX']
SIDE_ARM = [(388, 728), (505, 728), (512, 850), (516, 948), (408, 948), (385, 850)]   # hero_chien_nam side arm_n

# ---- tách món khỏi nền magenta
im = np.asarray(Image.open(a.src).convert('RGB')).astype(int)
r, gg, b = im[..., 0], im[..., 1], im[..., 2]
mag = ((r - gg > 70) & (b - gg > 60)) | ((r > 170) & (b > 170) & (gg < 110))
fg = nd.binary_opening(~mag, iterations=2)
lab, k = nd.label(fg, structure=np.ones((3, 3)))
sz = nd.sum(fg, lab, range(1, k + 1))
rgb = im.astype(np.uint8).copy()
edge = fg & nd.binary_dilation(mag, iterations=3)
rgb[edge & (r > 140) & (b > 110) & (np.minimum(r, b) - gg > 30)] = (55, 30, 25)   # viền pha hồng → nét tối


def pieces(n):
    """n mảng lớn nhất xếp trái → phải; mảnh nhỏ gần (dây, tua) gộp vào mảng gần nhất."""
    big = [i + 1 for i in np.argsort(sz)[::-1][:n]]
    keep = [i + 1 for i in range(k) if sz[i] >= 0.002 * sz.max() * 50 / 50 and sz[i] > 150]
    cxs = {i: np.nonzero(lab == i)[1].mean() for i in keep}
    cys = {i: np.nonzero(lab == i)[0].mean() for i in keep}
    # Muse có lúc xếp 3 hướng thành cột thay vì hàng → thứ tự trên → dưới
    vert = n > 1 and np.ptp([cys[i] for i in big]) > np.ptp([cxs[i] for i in big])
    out = sorted(big, key=lambda i: cys[i] if vert else cxs[i])
    grp = {bi: lab == bi for bi in out}
    for i in keep:
        if i in grp: continue
        near = min(out, key=lambda bi: abs(cys[i] - cys[bi]) if vert else abs(cxs[i] - cxs[bi]))
        grp[near] |= lab == i
    res = []
    for bi in out:
        m = grp[bi]
        ys, xs = np.nonzero(m)
        sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        res.append(np.dstack([rgb[sl], np.where(m[sl], 255, 0).astype(np.uint8)]))
    return res


def body(d):
    B = np.asarray(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'))
    al = B[..., 3] > 0
    ys = np.nonzero(al.any(1))[0]; t, bt = ys[0], ys[-1]; H = bt - t
    w = al.sum(1); lo, hi = t + int(H * 0.25), t + int(H * 0.55)
    neck = lo + int(np.argmin(w[lo:hi]))
    return B, al, neck, bt


def run(al, y, cx):
    row = np.nonzero(al[y])[0]
    if not len(row): return cx, cx
    # đoạn liền chứa cx
    xs = np.arange(al.shape[1]); x0 = cx
    while x0 > 0 and al[y, x0 - 1]: x0 -= 1
    x1 = cx
    while x1 < al.shape[1] - 1 and al[y, x1 + 1]: x1 += 1
    return x0, x1


def paste(cv, P, cx, cy):
    cv.alpha_composite(P, (round(cx - P.width / 2), round(cy - P.height / 2)))


def fit(p, w=None, h=None):
    P = Image.fromarray(p)
    if w is None: w = P.width * h / P.height
    if h is None: h = P.height * w / P.width
    return P.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS)


def arm_polys(d):
    x = XF[f'{g}_{d}']
    tn = lambda p: ((p[0] - x['tx']) / x['s'], (p[1] - x['ty']) / x['s'])
    if d == 'side': return [[tn(p) for p in SIDE_ARM]]
    return [[tn(p) for p in v[0]] for _, v in sorted(ARM_FIX[(g, d)].items())]


GF = {'down': (0.36, 0.70), 'up': (0.36, 0.70), 'side': (0.20, 0.54)}   # đoạn cổ tay trên đa giác tay (đỉnh → đáy)
GW = {'down': 0.95, 'up': 0.95, 'side': 0.5}
for d in ['down', 'side', 'up']:
    B, al, neck, feet = body(d)
    L = feet - neck
    cv = Image.new('RGBA', (B.shape[1], B.shape[0]))
    ys_, xs_ = np.nonzero(al[neck:neck + int(L * 0.5)])
    tcx = int(np.median(xs_))
    if slot == 'gloves':
        ps = pieces(2)
        for j, poly in enumerate(sorted(arm_polys(d), key=lambda p: np.mean([q[0] for q in p]))):
            pm = Image.new('L', cv.size); ImageDraw.Draw(pm).polygon(poly, fill=255)
            pm = np.asarray(pm) > 0
            pys = [q[1] for q in poly]; top, bot = min(pys), max(pys); span = bot - top
            f0, f1 = GF[d]
            g0 = int(top + f0 * span); g1 = int(top + f1 * span)
            cen = lambda y: np.nonzero(pm[y])[0].mean()
            c0, c1 = cen(g0), cen(g1)
            wdt = np.mean([pm[y].sum() for y in range(g0, g1)]) * GW[d]
            p = ps[j if d != 'side' else 1]
            P = fit(p, w=wdt, h=g1 - g0)
            ang = np.degrees(np.arctan2(c1 - c0, g1 - g0))
            P = P.rotate(ang, resample=Image.BICUBIC, expand=True)
            G = Image.new('RGBA', cv.size); paste(G, P, (c0 + c1) / 2, (g0 + g1) / 2)
            A = np.asarray(G).copy(); A[~nd.binary_dilation(pm, iterations=1), 3] = 0   # trong đa giác tay
            cv.alpha_composite(Image.fromarray(A))
    elif slot == 'belt':
        ps = pieces(3); p = ps[{'down': 0, 'side': 1, 'up': 2}[d]]
        y = neck + int(L * (0.40 if g == 'nam' else 0.37))
        # bề ngang eo: quần / áo ở hàng dưới eo một chút, bỏ tay (đoạn liền chứa tâm, cắt hai tay bằng đa giác tay)
        arms = np.zeros_like(al)
        if d != 'side':
            for poly in arm_polys(d):
                pm = Image.new('L', cv.size); ImageDraw.Draw(pm).polygon(poly, fill=255); arms |= np.asarray(pm) > 0
        x0, x1 = run(al & ~nd.binary_dilation(arms, iterations=4), y, tcx)
        w = (x1 - x0 + 1) * (0.8 if d == 'side' else 1.04)
        P = fit(p, w=w, h=min(p.shape[0] * w / p.shape[1], L * 0.11))
        paste(cv, P, (x0 + x1) / 2, y)
        if d == 'side':
            # nghiêng: tay gần buông trước hông → đai nằm SAU tay (bỏ điểm đai trên da tay, nới 2 px che nét viền tay)
            sk = (B[..., 0].astype(int) - B[..., 2] > 88) & (B[..., 0] > 244) & (B[..., 1] > 195) & al   # da: hồng cam sáng (áo be r-b<80, quần nâu r<200)
            sk = nd.binary_opening(sk, iterations=1)
            band = np.zeros_like(sk); band[int(y - L * 0.08):int(y + L * 0.08)] = True
            lab2, k2 = nd.label(sk & band)
            if k2:
                szs = nd.sum(sk & band, lab2, range(1, k2 + 1)); armm = lab2 == 1 + int(np.argmax(szs))
                A = np.asarray(cv).copy(); A[nd.binary_dilation(armm, iterations=3), 3] = 0; cv = Image.fromarray(A)
    elif slot == 'neck':
        ps = pieces(3); p = ps[{'down': 0, 'side': 1, 'up': 2}[d]]
        x0, x1 = run(al, neck, tcx); nw = x1 - x0 + 1
        if d == 'down':
            # dưới cằm (ô game: dây sát cằm + viền ngoài thành "râu")
            P = fit(p, w=p.shape[1] * L * 0.2 / p.shape[0] * 1.35, h=L * 0.2)   # U mở rộng: lòng dây lộ áo, không thành mảng tối ở ô 1x
            cv.alpha_composite(P, (round((x0 + x1) / 2 - P.width / 2), round(neck + L * 0.025)))
        elif d == 'side':
            P = fit(p, h=L * 0.12); cv.alpha_composite(P, (round(x1 - P.width * 0.9), round(neck + L * 0.05)))
        else:
            P = fit(p, w=nw * 1.25, h=L * 0.035); cv.alpha_composite(P, (round((x0 + x1) / 2 - P.width / 2), round(neck - L * 0.035)))
    elif slot == 'jade':
        p = pieces(1)[0]
        P = fit(p, h=L * 0.24)
        if d == 'side': P = P.resize((max(1, round(P.width * 0.7)), P.height), Image.LANCZOS)
        y = neck + int(L * (0.40 if g == 'nam' else 0.37))
        arms = np.zeros_like(al)
        if d != 'side':
            for poly in arm_polys(d):
                pm = Image.new('L', cv.size); ImageDraw.Draw(pm).polygon(poly, fill=255); arms |= np.asarray(pm) > 0
        x0, x1 = run(al & ~nd.binary_dilation(arms, iterations=4), y, tcx)
        hx = {'down': x1 - (x1 - x0) * 0.1, 'up': x0 + (x1 - x0) * 0.1, 'side': x1 - (x1 - x0) * 0.13}[d]   # nghiêng: trước bụng, không đè tay buông
        cv.alpha_composite(P, (round(hx - P.width / 2), round(y)))
    cv.save(f'{a.out}/{a.name}_{d}.png')
print('ok', a.name)
