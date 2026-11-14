"""muse_place_armor.py: áo giáp Muse vẽ riêng (3 hướng trước/nghiêng/sau, nền magenta, 1 ảnh) → out/norm/<name>_<dir>.png
đặt theo cổ / ngực / chân của thân gốc (out/norm/body_<g>_<dir>.png). Không so với thân → không rãnh / không mất màu trùng thân.
Lỗ kín trong món (ống tay nhìn thẳng vào) tô tối; lỗ cổ (phía trên) để trống cho cổ / đầu.
Dùng: python muse_place_armor.py raw/muse/armor_chien_p6.png armor_chien_nam_p6 [--len 0.45] [--w 1.1]"""
import argparse, numpy as np
from PIL import Image
from scipy import ndimage as nd

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('name')
ap.add_argument('--len', type=float, default=0.56, help='mép dưới áo ở bao nhiêu phần đoạn cổ→bàn chân')
ap.add_argument('--top', type=float, default=0.03, help='mép trên (vai / cổ áo) cao hơn cổ, theo đoạn cổ→chân')
ap.add_argument('--w', type=float, default=1.34, help='bề rộng áo / bề rộng thân (gồm tay) ở ngực')
ap.add_argument('--flip', action='store_true', help='lật mặt nghiêng (Muse vẽ quay trái)')
ap.add_argument('--keep-purple', action='store_true', help='món màu tím: không xoá pha hồng / tím')
ap.add_argument('--neckw', type=float, default=None, help='bề ngang vùng khoét cổ / bề ngang cổ thân')
ap.add_argument('--neckdy', type=float, default=0.07, help='lòng cổ tối tới tới dưới cổ bao nhiêu (theo đoạn cổ→chân)')
ap.add_argument('--neckcut', type=float, default=None)
ap.add_argument('--dark', type=int, default=170, help='ngưỡng tổng RGB lòng cổ tối')
ap.add_argument('--out', default='out/norm')
a = ap.parse_args()
g = 'nu' if '_nu_' in a.name else 'nam'
# nữ: cổ thon + cằm thấp → ở ô 1x hai mép cổ áo dựng sát cằm thành vệt "râu" → khoét rộng / sâu hơn
if a.neckw is None: a.neckw = 1.8 if g == 'nu' else 1.0
if a.neckcut is None: a.neckcut = 0.05 if g == 'nu' else 0.02

im = np.asarray(Image.open(a.src).convert('RGB')).astype(int)
mag = ((im[..., 0] - im[..., 1] > 70) & (im[..., 2] - im[..., 1] > 60)) | ((im[..., 0] > 170) & (im[..., 2] > 170) & (im[..., 1] < 110))
fg = nd.binary_opening(~mag, iterations=1)
lab, k = nd.label(fg, structure=np.ones((3, 3)))
sz = nd.sum(fg, lab, range(1, k + 1))
xs_all = np.nonzero(fg.any(0))[0]; X0, X1 = xs_all[0], xs_all[-1]
assign = np.zeros_like(lab)
for i in range(1, k + 1):
    if sz[i - 1] < 200: continue
    cx = np.nonzero(lab == i)[1].mean()
    assign[lab == i] = 1 + min(2, int((cx - X0) / ((X1 - X0 + 1) / 3)))
rgb = im.astype(np.uint8)
# viền hồng (pha magenta) ở mép món → kéo về màu viền tối
edge = fg & nd.binary_dilation(mag, iterations=2)
pink = edge & (im[..., 0] > 150) & (im[..., 2] > 120)
rgb[pink] = (60, 30, 25)
# bóng magenta trong ống tay (tím hồng đậm, Muse tô bóng nền vào trong) → bỏ, để lộ tay bên dưới / lấp như lỗ
if not a.keep_purple:
    mp = (np.abs(im[..., 0] - im[..., 2]) < 45) & (np.minimum(im[..., 0], im[..., 2]) - im[..., 1] > 40)
    mp = nd.binary_dilation(mp, iterations=1) & (np.minimum(im[..., 0], im[..., 2]) - im[..., 1] > 20)
    mag |= mp
    fg = nd.binary_opening(~mag, iterations=1)
    lab, k = nd.label(fg, structure=np.ones((3, 3)))
    sz = nd.sum(fg, lab, range(1, k + 1))
    assign = np.zeros_like(lab)
    for i in range(1, k + 1):
        if sz[i - 1] < 200: continue
        cx = np.nonzero(lab == i)[1].mean()
        assign[lab == i] = 1 + min(2, int((cx - X0) / ((X1 - X0 + 1) / 3)))


def body_geo(body):
    al = body[..., 3] > 0
    ys = np.nonzero(al.any(1))[0]; t, b = ys[0], ys[-1]; H = b - t
    w = al.sum(1)
    lo, hi = t + int(H * 0.25), t + int(H * 0.55)
    neck = lo + int(np.argmin(w[lo:hi]))
    L = b - neck
    row = al[neck + int(L * 0.15)]
    c = np.nonzero(row)[0]
    return neck, b, c[0], c[-1]


for j, d in enumerate(['down', 'side', 'up'], 1):
    m = assign == j
    ys, xs = np.nonzero(m)
    sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    mm = m[sl]
    filled = nd.binary_fill_holes(mm)
    holes, nh = nd.label(filled & ~mm)
    piece = np.dstack([rgb[sl], np.where(mm, 255, 0).astype(np.uint8)])
    for h in range(1, nh + 1):
        hm = holes == h
        if hm.sum() < 30: piece[hm] = (60, 30, 25, 255); continue
        if np.nonzero(hm)[0].mean() < 0.25 * mm.shape[0]: continue   # lỗ cổ
        # lỗ ống tay / nách: lấp bằng màu vải gần nhất (bỏ nét viền tối) + vòng nét viền quanh lỗ cũng lấp → mặt áo liền
        ring = nd.binary_dilation(hm, iterations=max(2, int(0.012 * mm.shape[0]))) & mm
        tgt = hm | (ring & (piece[..., :3].astype(int).sum(-1) < 200))
        good = mm & ~tgt & (piece[..., :3].astype(int).sum(-1) >= 200)
        _, (iy, ix) = nd.distance_transform_edt(~good, return_indices=True)
        piece[tgt, :3] = piece[iy[tgt], ix[tgt], :3]; piece[tgt, 3] = 255
    body = np.asarray(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'))
    neck, feet, cx0, cx1 = body_geo(body)
    L = feet - neck
    y0 = neck - a.top * L; y1 = neck + a.len * L
    sy = (y1 - y0) / piece.shape[0]
    sx = a.w * (1.15 if d == 'side' else 1) * (cx1 - cx0 + 1) / piece.shape[1]
    P = Image.fromarray(piece).resize((max(1, round(piece.shape[1] * sx)), max(1, round(piece.shape[0] * sy))), Image.LANCZOS)
    if d == 'side' and a.flip:
        P = P.transpose(Image.FLIP_LEFT_RIGHT)
    ox = round((cx0 + cx1) / 2 - P.width / 2)
    cv = Image.new('RGBA', (body.shape[1], body.shape[0]), (0, 0, 0, 0))
    cv.paste(P, (ox, round(y0)), P)
    if d == 'down':
        # cổ áo nhìn trước: Muse tô lòng cổ (mặt trong phía sau) tối, mép trên trùm lên cằm → sau viền ngoài thành "râu".
        # Bỏ phần áo đè lên đầu (trên dòng cổ, chỗ thân gốc có pixel) + mảng tối của lòng cổ trong bề ngang cổ → lộ cổ thân.
        al = body[..., 3] > 0
        nx = np.nonzero(al[neck])[0]; ncx = (nx[0] + nx[-1]) / 2; nhw = (nx[-1] - nx[0] + 1) / 2
        A = np.asarray(cv).copy()
        yy, xx = np.mgrid[:A.shape[0], :A.shape[1]]
        band = np.abs(xx - ncx) < nhw * a.neckw
        A[(yy < neck) & al & band, 3] = 0
        A[(yy < neck + a.neckcut * L) & (np.abs(xx - ncx) < nhw * a.neckw * 0.8), 3] = 0   # cổ áo sau (vạch ngang ngay dưới cằm)
        lum = A[..., :3].astype(int).sum(-1)
        dark = (A[..., 3] > 0) & (lum < a.dark) & band & (yy < neck + a.neckdy * L)
        A[dark, 3] = 0
        # mảnh vụn còn lại trong vùng cổ (sót sau khi bỏ lòng tối) → bỏ
        op = A[..., 3] > 0
        lab, k = nd.label(op)
        if k > 1:
            sz = nd.sum(op, lab, range(1, k + 1)); big = 1 + int(np.argmax(sz))
            A[op & (lab != big) & band & (yy < neck + a.neckdy * L * 2), 3] = 0
        cv = Image.fromarray(A)
    cv.save(f'{a.out}/{a.name}_{d}.png')
    print(d, 'sx %.3f sy %.3f' % (sx, sy), 'pos', ox, round(y0))
