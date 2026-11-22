"""muse_place.py: món đồ Muse vẽ riêng (3 hướng trước/nghiêng/sau trên nền magenta, 1 ảnh) → lớp out/norm/<name>_<dir>.png
đặt khớp vào ĐẦU của thân gốc (out/norm/body_<g>_<dir>.png). Không có bước so với thân → không rãnh / mắt sót.
Dùng: python muse_place.py raw/muse/helmet_chien_nam_p5.png helmet_chien_nam_p5 [--wk 1.18] [--top 0.10]
  wk  = bề rộng mũ / bề rộng sọ;  top = mũ trùm cao hơn đỉnh sọ bao nhiêu (theo chiều cao sọ).
  --one-scale: đo tỉ lệ ở hướng TRƯỚC rồi dùng chung cho nghiêng / sau (Muse vẽ 3 hướng cùng cỡ; đo riêng hướng nghiêng
               bị phần che gáy / lông mũ làm phồng → mũ nghiêng to quá).  --wk-side / --wk-up: hệ số riêng từng hướng.
  --grey: tóc — đưa về xám trung tính độ sáng trung vị 0.53 (client nhuộm bằng modulate HAIR_COLORS).
Ảnh ra cao hơn khung thân EXTRA hàng phía trên (lông mũ / búi cao không bị cắt; to_rig.py tự trừ)."""
import argparse, numpy as np
from PIL import Image
from scipy import ndimage as nd

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('name')
ap.add_argument('--wk', type=float, default=1.18)
ap.add_argument('--top', type=float, default=0.10)
ap.add_argument('--out', default='out/norm')
ap.add_argument('--one-scale', action='store_true')
ap.add_argument('--wk-side', type=float)
ap.add_argument('--wk-up', type=float)
ap.add_argument('--dx', type=float, default=0, help='dời ngang hướng nghiêng (theo bề rộng sọ, + = ra trước)')
ap.add_argument('--grey', action='store_true')
ap.add_argument('--flip-side', action='store_true', help='Muse vẽ hướng nghiêng quay TRÁI → lật cho quay phải')
ap.add_argument('--top-side', type=float)
ap.add_argument('--top-up', type=float)
ap.add_argument('--top-down', type=float, help='chỉ hướng trước: như --top (mặc định = --top); tỉ lệ --one-scale vẫn đo theo --top / --wk '
                'nên hướng nghiêng / sau không đổi — dùng nâng vành trán khỏi mắt ở hướng trước (place_helmets.sh down_g)')
ap.add_argument('--cap', action='store_true', help='mũ có mào / trâm / vương miện (Mưu): đo thân mũ = dải rộng liền nhau quanh hàng rộng nhất '
                'ở 60%% dưới, đi lên tới khi hẹp < 65%% → mào / hộp mũ / trâm phía trên không làm sai tỉ lệ / đỉnh')
ap.add_argument('--rot-side', type=float, default=0, help='xoay hướng nghiêng (độ, + = ngược chiều kim đồng hồ: mép trước mũ '
                'nâng lên khỏi mắt, sau gáy hạ xuống) — Muse vẽ khăn / mũ nghiêng cúi về trước')
ap.add_argument('--seal', action='store_true', help='mũ có miếng che má loe ra / vành không ôm cằm-gáy (Xạ P3, khăn Xạ P1): khe nền kín '
                'giữa mũ và thân trọc (đứng yên, trong bao lồi của mũ) → tô màu nét viền tối của chính mũ (mặt trong / bóng miếng che '
                'má) — hết lỗ nhìn xuyên 1–12 px ở má / góc vành (thân dưới cằm, cổ áo, giáp nằm ngoài bao lồi → không bị phủ)')
ap.add_argument('--despill', action='store_true', help='ảnh Muse độ phân giải thấp: viền hồng (trộn nền magenta) sát nền → nâu sẫm nét viền')
a = ap.parse_args()
g = 'nu' if '_nu_' in a.name else 'nam'

im = np.asarray(Image.open(a.src).convert('RGB')).astype(int)
mag = (im[..., 0] > 170) & (im[..., 2] > 170) & (im[..., 1] < 110)
fg = nd.binary_opening(~mag, iterations=1)
if a.despill:
    near = nd.binary_dilation(mag, iterations=3) & ~mag
    im[near & (np.minimum(im[..., 0], im[..., 2]) - im[..., 1] > 25)] = (58, 34, 28)
lab, k = nd.label(fg, structure=np.ones((3, 3)))
sz = nd.sum(fg, lab, range(1, k + 1))
# 3 khối lớn nhất theo thứ tự trái → phải = trước / nghiêng / sau; mảnh nhỏ gần khối nào gộp vào khối đó (lông mũ rời)
big = [i + 1 for i in np.argsort(sz)[::-1][:3]]
cx = {i: np.nonzero(lab == i)[1].mean() for i in big}
big.sort(key=lambda i: cx[i])
assign = np.zeros_like(lab)
for j, i in enumerate(big, 1):
    assign[lab == i] = j
for i in range(1, k + 1):
    if i in big or sz[i - 1] < 30:
        continue
    x = np.nonzero(lab == i)[1].mean()
    assign[lab == i] = 1 + int(np.argmin([abs(x - cx[b]) for b in big]))
if a.grey:
    L = im @ np.array([.299, .587, .114]) / 255
    med = np.median(L[~mag & fg])
    L = L ** (np.log(0.53) / np.log(max(1e-3, min(0.95, med))))
    im = np.clip(L[..., None] * np.array([1.03, 1.0, 0.95]) * 255, 0, 255).astype(int)
rgba = np.dstack([im, np.zeros(im.shape[:2], int)]).astype(np.uint8)
EXTRA = 170
EXTRA_X = 100   # mỗi bên trái / phải (đuôi tóc / lông mũ vươn ra sau)
S0 = None


def cap_rows(pa):
    """(đỉnh thân mũ, hàng rộng nhất, bề rộng trung vị) — đỉnh = đi lên từ hàng rộng nhất (60% dưới) tới khi hẹp < 65%."""
    pr = pa.sum(1); n = len(pr); y0 = int(n * 0.4)
    m = y0 + int(np.argmax(pr[y0:])); y = m
    while y > 0 and pr[y - 1] > 0.65 * pr[m]:
        y -= 1
    return y, m, float(np.median(pr[y:m + 1]))


def skull(body):
    """(x0, x1, top, h) của sọ: từ đỉnh tới cổ (hàng hẹp nhất trong 25–55% chiều cao thân)."""
    al = body[..., 3] > 0
    ys = np.nonzero(al.any(1))[0]; t, b = ys[0], ys[-1]; H = b - t
    w = al.sum(1)
    lo, hi = t + int(H * 0.25), t + int(H * 0.55)
    neck = lo + int(np.argmin(w[lo:hi]))
    hh = neck - t
    # bề rộng sọ đo ở đoạn 15–40% chiều cao đầu (trên tai: tai làm sọ rộng giả)
    band = al[t + int(hh * 0.15):t + int(hh * 0.40)]
    cols = np.nonzero(band.any(0))[0]
    return cols[0], cols[-1], t, hh


for j, d in enumerate(['down', 'side', 'up'], 1):
    m = assign == j
    ys, xs = np.nonzero(m)
    piece = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    piece[..., 3] = np.where(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 255, 0)
    if d == 'side' and a.flip_side:
        piece = piece[:, ::-1].copy()
    if d == 'side' and a.rot_side:
        piece = np.asarray(Image.fromarray(piece).rotate(a.rot_side, Image.BICUBIC, expand=True)).copy()
        piece[..., 3] = np.where(piece[..., 3] > 127, 255, 0)
    body = np.asarray(Image.open(f'out/norm/body_{g}_{d}.png').convert('RGBA'))
    x0, x1, top, hh = skull(body)
    sw = x1 - x0 + 1
    # bề rộng thân mũ = hàng rộng nhất (lông mũ hẹp hơn nên không ảnh hưởng)
    pc = piece[..., :3].astype(int)
    plume = (pc[..., 0] > 140) & (pc[..., 1] < 90) & (pc[..., 2] < 90)       # lông / tua đỏ: không tính khi đo
    if plume.sum() > 0.3 * (piece[..., 3] > 0).sum():   # cả món màu đỏ (khăn đỏ) → không phải lông mũ
        plume[:] = False
    core = (piece[..., 3] > 0) & ~nd.binary_dilation(plume, iterations=2)
    pr = core.sum(1)
    body_rows = np.nonzero(pr > 0.5 * pr.max())[0]          # thân vòm (lông mũ hẹp → loại)
    pw = np.median(pr[body_rows[0]:body_rows[0] + max(1, (body_rows[-1] - body_rows[0]) // 2)])
    if a.cap:
        pw = cap_rows(core)[2]
    wk = {'side': a.wk_side, 'up': a.wk_up}.get(d) or a.wk
    s = sw * wk / pw
    if a.one_scale:
        if S0 is None: S0 = s
        else: s = S0 * wk / a.wk
    P = Image.fromarray(piece).resize((max(1, round(piece.shape[1] * s)), max(1, round(piece.shape[0] * s))), Image.LANCZOS)
    Pc = np.asarray(P)[..., :3].astype(int)
    pl = (Pc[..., 0] > 140) & (Pc[..., 1] < 90) & (Pc[..., 2] < 90)
    if not plume.any(): pl[:] = False
    pa = (np.asarray(P)[..., 3] > 0) & ~nd.binary_dilation(pl, iterations=2)
    rows = pa.sum(1)
    dome = int(np.nonzero(rows > 0.5 * rows.max())[0][0])  # đỉnh vòm mũ (bỏ qua lông mũ phía trên)
    r0 = dome + max(1, int((len(rows) - dome) * 0.3))
    if a.cap:
        dome, mrow, _ = cap_rows(pa); r0 = (dome + mrow) // 2
    wide = np.nonzero(pa[r0])[0]
    cxp = (wide[0] + wide[-1]) / 2
    ox = round((x0 + x1) / 2 - cxp + (a.dx * sw if d == 'side' else 0)) + EXTRA_X
    tp = {'side': a.top_side, 'up': a.top_up, 'down': a.top_down}.get(d)
    tp = a.top if tp is None else tp
    oy = round(top - tp * hh - dome) + EXTRA
    cv = Image.new('RGBA', (body.shape[1] + 2 * EXTRA_X, body.shape[0] + EXTRA), (0, 0, 0, 0))
    if ox < 0 or ox + P.width > cv.width: print('  CẮT NGANG', d)
    if oy < 0: print('  CẮT ĐỈNH', -oy, 'px', d)
    cv.alpha_composite(P, (max(0, ox), max(0, oy))) if ox >= 0 and oy >= 0 else cv.paste(P, (ox, oy), P)
    if a.seal:
        from PIL import ImageDraw
        from scipy.spatial import ConvexHull
        A = np.asarray(cv).copy(); hm = A[..., 3] > 127
        bm = np.zeros_like(hm); bm[EXTRA:, EXTRA_X:EXTRA_X + body.shape[1]] = body[..., 3] > 127
        hole = nd.binary_fill_holes(hm | bm) & ~(hm | bm)
        ys, xs = np.nonzero(hm); pts = np.c_[xs, ys]; hv = pts[ConvexHull(pts).vertices]
        hull = Image.new('L', cv.size, 0); ImageDraw.Draw(hull).polygon([tuple(map(int, q)) for q in hv], fill=255)
        hole &= np.asarray(hull) > 0
        if hole.any():
            dark = hm & (A[..., :3].astype(int).mean(-1) < 70)
            A[hole, :3] = np.median(A[dark][:, :3], axis=0).astype(np.uint8) if dark.sum() > 50 else (42, 26, 18)
            A[hole, 3] = 255
            cv = Image.fromarray(A)
        print(d, 'seal', int(hole.sum()), 'px')
    cv.save(f'{a.out}/{a.name}_{d}.png')
    print(d, 'skull w', sw, 'scale %.3f' % s, 'pos', ox, oy)
