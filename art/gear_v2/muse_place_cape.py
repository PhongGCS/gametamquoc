"""muse_place_cape.py: áo choàng Muse vẽ riêng (3 hướng trước/nghiêng/sau, nền magenta, 1 ảnh) → out/norm/<name>_<dir>.png
đặt theo cổ / vai / chân của thân gốc (out/norm/body_<g>_<dir>.png). Không so với thân → không rãnh.
Dùng: python muse_place_cape.py raw/muse/cape_p3.png cape_x_nam_p3 [--len 0.85] [--top 0.02]
  len = mép dưới áo ở bao nhiêu phần đoạn cổ→bàn chân; top = cổ áo cao hơn cổ (theo đoạn cổ→chân)."""
import argparse, numpy as np
from PIL import Image
from scipy import ndimage as nd

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('name')
ap.add_argument('--len', type=float, default=0.85)
ap.add_argument('--wk', type=float, default=1.35, help='bề rộng mặt sau / bề rộng vai (gồm tay)')
ap.add_argument('--top', type=float, default=0.03)
ap.add_argument('--out', default='out/norm')
a = ap.parse_args()
g = 'nu' if '_nu_' in a.name else 'nam'

im = np.asarray(Image.open(a.src).convert('RGB')).astype(int)
mag = (im[..., 0] > 170) & (im[..., 2] > 170) & (im[..., 1] < 110)
fg = nd.binary_opening(~mag, iterations=1)
lab, k = nd.label(fg, structure=np.ones((3, 3)))
sz = nd.sum(fg, lab, range(1, k + 1))
xs_all = np.nonzero(fg.any(0))[0]; X0, X1 = xs_all[0], xs_all[-1]
# chia 3 phần theo hoành độ (mặt trước có thể là 2 vạt rời)
assign = np.zeros_like(lab)
for i in range(1, k + 1):
    if sz[i - 1] < 200: continue
    cx = np.nonzero(lab == i)[1].mean()
    assign[lab == i] = 1 + min(2, int((cx - X0) / ((X1 - X0 + 1) / 3)))
rgba = np.dstack([im, np.zeros(im.shape[:2], int)]).astype(np.uint8)


def body_geo(body):
    al = body[..., 3] > 0
    ys = np.nonzero(al.any(1))[0]; t, b = ys[0], ys[-1]; H = b - t
    w = al.sum(1)
    lo, hi = t + int(H * 0.25), t + int(H * 0.55)
    neck = lo + int(np.argmin(w[lo:hi]))
    # vai: hàng rộng nhất ngay dưới cổ (bỏ tay: lấy đoạn 0–8% dưới cổ)
    sh = al[neck + int(H * 0.04):neck + int(H * 0.08)]
    cols = np.nonzero(sh.any(0))[0]
    nc = np.nonzero(al[neck])[0]
    return neck, b, cols[0], cols[-1], (nc[0] + nc[-1]) / 2


BW = np.nonzero((assign == 3).any(0))[0]; BW = BW[-1] - BW[0] + 1   # bề rộng mặt sau trong ảnh Muse
for j, d in enumerate(['down', 'side', 'up'], 1):
    m = assign == j
    ys, xs = np.nonzero(m)
    piece = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    piece[..., 3] = np.where(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 255, 0)
    body = np.asarray(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'))
    neck, feet, sx0, sx1, ncx = body_geo(body)
    L = feet - neck
    y0 = neck - a.top * L; y1 = neck + a.len * L
    s = (y1 - y0) / piece.shape[0]
    sxk = s if d == 'side' else a.wk * (sx1 - sx0) / BW   # trước / sau: ngang theo vai, dọc theo độ dài
    P = Image.fromarray(piece).resize((max(1, round(piece.shape[1] * sxk)), max(1, round(piece.shape[0] * s))), Image.LANCZOS)
    if d == 'side':   # Muse vẽ mặt nghiêng quay TRÁI (vạt bay sang phải) → lật cho khớp thân quay phải
        P = P.transpose(Image.FLIP_LEFT_RIGHT)
    pa = np.asarray(P)[..., 3] > 0
    if d == 'side':
        # mặt nghiêng quay phải: mép phải cổ áo (hàng trên cùng 8%) đặt hơi trước tâm cổ
        tr = np.nonzero(pa[:max(1, int(P.height * 0.08))].any(0))[0]
        ox = round(ncx + 0.12 * (sx1 - sx0) - tr[-1])
    else:
        ox = round((sx0 + sx1) / 2 - P.width / 2)
    oy = round(y0)
    cv = Image.new('RGBA', (body.shape[1], body.shape[0]), (0, 0, 0, 0))
    cv.paste(P, (ox, oy), P)
    cv.save(f'{a.out}/{a.name}_{d}.png')
    print(d, 'scale %.3f' % s, 'w', P.width, 'shoulder', sx1 - sx0, 'pos', ox, oy)
