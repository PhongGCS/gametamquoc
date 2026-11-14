"""muse_place_legs.py: quần / giày Muse vẽ riêng (3 hướng trước/nghiêng/sau, nền magenta, 1 ảnh) → out/norm/<name>_<dir>.png
đặt theo mốc chân của thân gốc (out/norm/body_<g>_<dir>.png): mép quần lót nâu (hem), đáy bàn chân (F), bề ngang quần lót.
Giày hướng trước / sau: tách 2 chiếc, đặt từng chiếc lên từng bàn chân. In tỉ lệ quần lót thân còn lộ (phải ~0).
Dùng: python muse_place_legs.py raw/muse/pants_chien_p1.png pants_chien_nam_p1 [--w 1.08] [--top 0.10] [--bot 0.24]"""
import argparse, numpy as np
from PIL import Image
from scipy import ndimage as nd

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('name')
ap.add_argument('--w', type=float, default=None, help='bề ngang quần / bề ngang quần lót thân')
ap.add_argument('--top', type=float, default=0.10, help='quần: mép trên cao hơn hem bao nhiêu (theo L = F − hem)')
ap.add_argument('--bot', type=float, default=0.12, help='quần: mép dưới cách đáy chân bao nhiêu L')
ap.add_argument('--btop', type=float, default=0.46, help='giày: mép trên cách đáy chân bao nhiêu L')
ap.add_argument('--bw', type=float, default=1.22, help='giày: bề ngang / bề ngang bàn chân')
ap.add_argument('--out', default='out/norm')
a = ap.parse_args()
g = 'nu' if '_nu_' in a.name else 'nam'
boots = a.name.startswith('boots')
if a.w is None: a.w = 1.10

im = np.asarray(Image.open(a.src).convert('RGB')).astype(int)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
mag = ((R - G > 70) & (B - G > 60)) | ((R > 170) & (B > 170) & (G < 110))
mp = (np.abs(R - B) < 45) & (np.minimum(R, B) - G > 40)
mag |= nd.binary_dilation(mp, iterations=1) & (np.minimum(R, B) - G > 20) if 'muu_p6' not in a.src else mag
if 'muu_p6' not in a.src:   # bóng nền magenta tối (khe giữa hai ống quần) → nền
    mag |= (R - G > 30) & (B - G > 30) & (np.abs(R - B) < 70)
    if 'chien' not in a.src:   # đồ không đỏ: đỏ tím sẫm (90,10,25) = bóng magenta lọt vào khe
        mag |= (R - G > 50) & (B >= G - 5) & (G < 45)
fg = nd.binary_opening(~mag, iterations=1)
lab, k = nd.label(fg, structure=np.ones((3, 3)))
sz = nd.sum(fg, lab, range(1, k + 1))
keep = [i + 1 for i in range(k) if sz[i] >= 0.01 * sz.max()]
xs_all = np.nonzero(np.isin(lab, keep).any(0))[0]; X0, X1 = xs_all[0], xs_all[-1]
assign = np.zeros_like(lab)
for i in keep:
    cx = np.nonzero(lab == i)[1].mean()
    assign[lab == i] = 1 + min(2, int((cx - X0) / ((X1 - X0 + 1) / 3)))
rgb = im.astype(np.uint8).copy()
edge = fg & nd.binary_dilation(mag, iterations=2)
rgb[edge & (R > 150) & (B > 120)] = (60, 30, 25)


def piece_of(m):
    ys, xs = np.nonzero(m)
    sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    mm = m[sl]
    p = np.dstack([rgb[sl], np.where(mm, 255, 0).astype(np.uint8)])
    filled = nd.binary_fill_holes(mm)
    holes, nh = nd.label(filled & ~mm)
    for h in range(1, nh + 1):   # lỗ kín (giữa hai ống quần phía trên, khoá giày…) → lấp màu vải gần nhất
        hm = holes == h
        good = mm & ~hm & (p[..., :3].astype(int).sum(-1) >= 160)
        _, (iy, ix) = nd.distance_transform_edt(~good, return_indices=True)
        p[hm, :3] = p[iy[hm], ix[hm], :3]; p[hm, 3] = 255
    return p


def geo(body):
    al = body[..., 3] > 0
    r, gg, b = (body[..., i].astype(int) for i in range(3))
    br = al & (r - b > 40) & (r < 235) & (r > 110) & (gg < 0.86 * r)
    ys = np.nonzero(al.any(1))[0]; F = ys[-1]
    cnt = br.sum(1); wid = al.sum(1)
    ok = cnt > 0.3 * np.maximum(1, wid)
    hem = next(y for y in range(ys[0] + (F - ys[0]) // 2, F) if ok[y:y + 12].all())
    L = F - hem
    rows = br[hem + int(0.25 * L):hem + int(0.5 * L)]   # dưới bàn tay → chỉ quần lót
    c = np.nonzero(rows.sum(0) > 2)[0]
    return al, br, hem, F, L, c[0], c[-1]


def widen(A, br, ya, yb, m=4, rows=None):
    """giãn từng hàng quần cho phủ hết bề ngang quần lót thân (quần lót phồng ở gối) — kiểu quần túm chibi."""
    lab, k = nd.label(br)
    if k: br = lab == 1 + int(np.argmax(nd.sum(br, lab, range(1, k + 1))))
    A = A.copy(); H = A.shape[0]
    t0 = np.full(H, np.nan); t1 = np.full(H, np.nan); p0 = t0.copy(); p1 = t0.copy()
    for y in range(ya, yb):
        px = np.nonzero(A[y, :, 3] > 0)[0]
        if len(px) < 2: continue
        p0[y], p1[y] = px[0], px[-1]
        bx = np.nonzero(br[y])[0]
        t0[y], t1[y] = (min(px[0], bx[0] - m), max(px[-1], bx[-1] + m)) if len(bx) else (px[0], px[-1])
    ok = ~np.isnan(p0)
    d0 = np.where(ok, t0 - p0, 0); d1 = np.where(ok, t1 - p1, 0)
    d0 = nd.grey_erosion(d0, size=15); d1 = nd.grey_dilation(d1, size=15)      # mượt, không cắn bớt
    d0 = nd.uniform_filter1d(d0, 9); d1 = nd.uniform_filter1d(d1, 9)
    if rows is not None:   # chỉ giãn trong dải hàng này (nghiêng: cổ chân), mép dải thuôn dần
        w = np.zeros(H); w[rows[0]:rows[1]] = 1; w = nd.uniform_filter1d(w, 11)
        d0 *= w; d1 *= w
    out = A.copy()
    for y in np.nonzero(ok)[0]:
        a0, a1 = p0[y], p1[y]; sp = a1 - a0
        e0 = max(-0.25 * sp, min(0, d0[y])); e1 = min(0.25 * sp, max(0, d1[y]))
        if e0 == 0 and e1 == 0: continue
        # chỉ giãn 30% bề ngang phía mép (giữ nguyên hoa văn / vạt giữa); giới hạn 25% bề ngang
        q0, q1 = a0 + 0.3 * sp, a1 - 0.3 * sp
        xs = np.arange(int(np.floor(a0 + e0)), int(np.ceil(a1 + e1)) + 1)
        src = xs.astype(float).copy()
        L_ = xs < q0; R_ = xs > q1
        src[L_] = q0 - (q0 - xs[L_]) * (q0 - a0) / (q0 - a0 - e0)
        src[R_] = q1 + (xs[R_] - q1) * (a1 - q1) / (a1 - q1 + e1)
        src = np.clip(np.round(src).astype(int), 0, A.shape[1] - 1)
        xs = np.clip(xs, 0, A.shape[1] - 1)
        out[y, :] = 0
        out[y, xs] = A[y, src]
    return out


def put(cv, piece, x0, y0, w, h):
    P = Image.fromarray(piece).resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS)
    cv.alpha_composite(P, (round(x0), round(y0)))


for j, d in enumerate(['down', 'side', 'up'], 1):
    body = np.asarray(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'))
    al, br, hem, F, L, bx0, bx1 = geo(body)
    cv = Image.new('RGBA', (body.shape[1], body.shape[0]), (0, 0, 0, 0))
    m = assign == j
    if not boots:
        p = piece_of(m)
        y0 = hem - a.top * L; y1 = F - a.bot * L
        w = a.w * (bx1 - bx0 + 1)
        put(cv, p, (bx0 + bx1) / 2 - w / 2, y0, w, y1 - y0)
        A = widen(np.asarray(cv), br, int(y0), int(y1))
        bl_, bk_ = nd.label(br)
        brm = bl_ == 1 + int(np.argmax(nd.sum(br, bl_, range(1, bk_ + 1))))
        yy = np.arange(A.shape[0])[:, None]
        if d == 'side':   # vạt / mũi vạt chìa xa khỏi thân (Muse vẽ phối cảnh) → cắt theo bề ngang thân + 6 px
            alx = np.where(al, np.arange(al.shape[1])[None, :], -1).max(1)
            aln = np.where(al, np.arange(al.shape[1])[None, :], 10 ** 6).min(1)
            xx = np.arange(A.shape[1])[None, :]
            cut = ((xx > alx[:, None] + 6) | (xx < aln[:, None] - 6)) & (yy > hem + 0.3 * L)
            A = A.copy(); A[cut, 3] = 0
        # quần lót thân còn lộ trong tầm quần (khe giữa vạt và ống, mép phồng) → tô màu vải gần nhất
        hole = brm & (A[..., 3] < 128) & (yy >= y0) & (yy <= y1)
        if hole.any():
            # chỉ lấy màu VẢI chính (gần trung vị màu quần) → không kéo vệt viền vàng / bạc của vạt vào chỗ lấp
            op = A[..., 3] >= 200
            med = np.median(A[op][:, :3].astype(int), axis=0)
            good = op & (np.abs(A[..., :3].astype(int) - med).sum(-1) < 90)
            _, (iy, ix) = nd.distance_transform_edt(~good, return_indices=True)
            A = A.copy(); A[hole, :3] = A[iy[hole], ix[hole], :3]; A[hole, 3] = 255
        cv = Image.fromarray(A)
    else:
        y0 = F - a.btop * L
        band = al.copy(); band[:int(F - 0.28 * L)] = False
        fl, fk = nd.label(band)
        fs = nd.sum(band, fl, range(1, fk + 1))
        feet = sorted([nd.find_objects(fl)[i] for i in range(fk) if fs[i] > 0.15 * fs.max()], key=lambda s: s[1].start)
        bl, bk = nd.label(m)
        bs = nd.sum(m, bl, range(1, bk + 1))
        parts = sorted([(nd.find_objects(bl)[i], i + 1) for i in range(bk) if bs[i] > 0.25 * bs.max()], key=lambda s: s[0][1].start)
        if d != 'side' and len(parts) == 1:   # hai chiếc dính nhau → cắt ở cột ít điểm nhất giữa đôi
            sl = parts[0][0]; sub = (bl[sl] == parts[0][1])
            cnt = sub.sum(0); W_ = len(cnt); c0, c1 = int(0.3 * W_), int(0.7 * W_)
            cut = sl[1].start + c0 + int(np.argmin(cnt[c0:c1]))
            mL = (bl == parts[0][1]); mR = mL.copy(); mL[:, cut:] = False; mR[:, :cut] = False
            bl = np.where(mL, 1, np.where(mR, 2, 0)); parts = [(None, 1), (None, 2)]
        if d != 'side' and len(parts) != 2: print('  ! giày', d, 'Muse vẽ', len(parts), 'mảnh')
        for n, fsl in enumerate(feet):
            if d != 'side' and len(parts) == 2 and len(feet) == 2:
                p = piece_of(bl == parts[n][1])
            else:
                p = piece_of(m)
            fx0, fx1, fy1 = fsl[1].start, fsl[1].stop, fsl[0].stop
            if d == 'side':   # gót giày ở gót chân; nếu 1 bàn chân phủ cả cổ chân lẫn mũi chân
                w = 1.18 * (fx1 - fx0); x0 = fx0 - 3
            elif len(feet) == 2:
                w = a.bw * (fx1 - fx0); x0 = (fx0 + fx1) / 2 - w / 2
            else:
                w = a.bw * 0.92 * (fx1 - fx0); x0 = (fx0 + fx1) / 2 - w / 2
            put(cv, p, x0, y0, w, fy1 + 3 - y0)
    if boots:   # bàn chân / cổ chân thân lòi ra ngoài giày (nghiêng: cổ chân quấn vải trước ống giày) → giãn hàng
        ft = al.copy(); ft[:int(F - a.btop * L) + 2] = False
        if d != 'side':
            cv = Image.fromarray(widen(np.asarray(cv), ft, int(F - a.btop * L), F + 3, m=2))
        else:
            cv = Image.fromarray(np.asarray(cv))
    A = np.asarray(cv)
    exposed = br & (A[..., 3] < 128)
    print(d, f'hem {hem} F {F} lộ quần lót {exposed.sum() / max(1, br.sum()):.3f}' if not boots else f'F {F}')
    cv.save(f'{a.out}/{a.name}_{d}.png')
