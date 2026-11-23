"""p3_side_plate.py SRC OUT [--cx 233] [--half 10] : Mũ Nho P3 (Muse p3_b) — hướng nghiêng Muse vẽ phiến mão thành que mảnh;
thay bằng CHÍNH phiến mão của hướng trước (viền bạc + nút thắt trên đỉnh) thu hẹp kiểu cắt-ghép (giữ nguyên viền trái / phải,
bỏ phần giữa) đặt thẳng đứng lên đỉnh mũ nghiêng → 3 hướng đọc là một mũ. Toạ độ theo ảnh Muse 498x321 (p3_b)."""
import sys, argparse, numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--cx', type=int, default=233); ap.add_argument('--half', type=int, default=10)
ap.add_argument('--mode', default='slice', help='slice = cắt-ghép giữ viền; scale = co ngang tỉ lệ (giữ dáng lục giác đỉnh nhọn)')
ap.add_argument('--k', type=float, default=0.45)
ap.add_argument('--ribbon-dx', type=int, default=0, help='dời dải ngang (px, âm = về phía mặt / gáy) rồi vẽ lại mũ đè lên: dải buông từ dưới vành, nằm sát gáy')
ap.add_argument('--ribbon', type=float, default=0, help='dải sau gáy (hướng nghiêng): uốn thẳng, buông chéo ra sau với độ dốc này (px ngang / px dọc) — Muse vẽ đuôi dải cong ngược vào gáy → khe nền kín giữa dải và lưng áo')
a = ap.parse_args()
im = np.asarray(Image.open(a.src).convert('RGB')).copy()
MAG = np.array([255, 0, 255], np.uint8)
mag = (im[..., 0] > 170) & (im[..., 2] > 170) & (im[..., 1] < 110)
# --- phiến mão hướng trước: cột 76..124 (viền tối ngoài), hàng 40..125; nút thắt cột 94..107 hàng 40..60
P0, P1, T, B = 76, 125, 40, 126
plate = im[T:B, P0:P1].copy(); pm = ~mag[T:B, P0:P1]
# hàng dưới 108: hai bên phiến là thân mũ (không phải phiến) → chỉ giữ trong viền phiến (cột viền tối ngoài cùng mỗi hàng ở trên)
# viền ngoài phiến gần như thẳng đứng → dùng cột ngoài cùng của hàng 100 cho các hàng dưới
r = 100 - T
xs = np.nonzero(pm[r])[0]; l0, r0 = xs[0], xs[-1]
pm[108 - T:, :l0] = False; pm[108 - T:, r0 + 1:] = False
H = a.half
W = plate.shape[1]
cols = list(range(0, H)) + list(range(W - H, W))
side = plate[:, cols]; sm = pm[:, cols]
# nút thắt + đỉnh nhọn: lấy cột giữa (tâm phiến) đè lên giữa phiến hẹp
c = (l0 + r0) // 2; kw = 7
knot = plate[:, c - kw:c + kw + 1]; km = pm[:, c - kw:c + kw + 1]
top_rows = slice(0, 62 - T)   # nút + đỉnh nhọn (trên vai phiến)
side[top_rows, H - kw:H + kw + 1] = np.where(km[top_rows][..., None], knot[top_rows], side[top_rows, H - kw:H + kw + 1])
sm[top_rows, H - kw:H + kw + 1] |= km[top_rows]
# vai phiến hai bên (cột ngoài) ở hàng trên vai đã có; phần giữa trên vai lấy theo nút → nối liền
if a.mode == 'scale':
    rgba = np.dstack([plate, np.where(pm, 255, 0).astype(np.uint8)])
    I = Image.fromarray(rgba, 'RGBA').convert('RGBa')
    nw = max(4, round(W * a.k)); nw += nw % 2
    I = I.resize((nw, plate.shape[0]), Image.LANCZOS).convert('RGBA')
    A = np.asarray(I); side = A[..., :3].copy(); sm = A[..., 3] > 110; H = nw // 2
    # nút thắt (trên đỉnh nhọn) giữ nguyên cỡ như hướng trước
    kr = 54 - T
    ko = H - kw
    side[:kr, max(0, ko):ko + 2 * kw + 1][km[:kr, max(0, -ko):]] = knot[:kr, max(0, -ko):][km[:kr, max(0, -ko):]]
    sm[:kr, max(0, ko):ko + 2 * kw + 1] |= km[:kr, max(0, -ko):]
# --- hướng nghiêng: bỏ que (mọi pixel trên đỉnh vòm mũ ở cột 224..253), đỉnh vòm nội suy 223:117 → 240:111
def dome_top(x):
    if x <= 223: return None
    if x <= 240: return 117 + (111 - 117) * (x - 223) / (240 - 223)
    return {241: 111, 242: 111, 243: 111, 244: 111, 245: 111, 246: 110, 247: 110, 248: 110, 249: 110, 250: 110, 251: 110,
            252: 109, 253: 109}.get(x)
for x in range(224, 254):
    t = int(round(dome_top(x)))
    im[:t, x] = MAG
# viền tối mới cho đỉnh vòm chỗ que đã bỏ (cột 224..240): chép 3 hàng viền của cột 222
edge = im[118:121, 222].copy()
for x in range(224, 241):
    t = int(round(dome_top(x))); im[t:t + 3, x] = edge
# --- dán phiến hẹp: tâm cột cx, đáy phiến (hàng B) chồng lên vòm như hướng trước (đáy phiến dưới mép vòm ~13 px)
cx = a.cx; x0 = cx - H; yb = int(round(dome_top(cx) if dome_top(cx) else 112)) + 12
y0 = yb - side.shape[0]
reg = im[y0:yb, x0:x0 + 2 * H]
reg[sm] = side[sm]
if a.ribbon or a.ribbon_dx:
    # dải sau gáy: Muse vẽ cong chữ C buông TÁCH khỏi gáy, đuôi quặt vào → trong game đuôi chạm lưng áo / áo choàng, khe nền
    # giữa dải và gáy thành lỗ kín (823 px / 41 khung nam). Như các Mũ Nho khác (P1/P2/P4/P5): dải nằm SÁT gáy / lưng áo.
    # Tách dải (dưới góc vành sau), kéo dài lên 12 px (chui dưới vành), xoay a.ribbon độ quanh điểm gắn (âm = đuôi vào gáy),
    # dời a.ribbon_dx px (âm = về phía gáy) rồi vẽ lại phần mũ đè lên → dải chui ra từ dưới vành.
    Y0, X0, X1, Y1 = 215, 262, 330, 300
    mg = (im[..., 0] > 170) & (im[..., 2] > 170) & (im[..., 1] < 110)
    reg = im[Y0:Y1, X0:X1].copy(); m2 = ~mg[Y0:Y1, X0:X1]
    ys = np.nonzero(m2.any(1))[0]; top = ys[0]
    E = 12
    rgba = np.zeros((Y1 - Y0 + E, X1 - X0, 4), np.uint8)
    rgba[E:, :, :3] = reg; rgba[E:, :, 3] = np.where(m2, 255, 0)
    for k in range(E + top):   # kéo dài lên: chép hàng trên cùng của dải
        rgba[k] = rgba[E + top]
    R = Image.fromarray(rgba, 'RGBA').convert('RGBa').rotate(a.ribbon, Image.BICUBIC, center=(291 - X0, E + top),
                                                              translate=(a.ribbon_dx, 0)).convert('RGBA')
    A = np.asarray(R).astype(float); al = A[..., 3:4] / 255
    cap = im.copy(); capm = ~mg.copy(); capm[Y0:Y1, X0:X1] = False   # phần mũ (trừ dải)
    im[Y0:Y1, X0:X1] = MAG
    y0 = Y0 - E
    base = im[y0:Y1, X0:X1].astype(float)
    im[y0:Y1, X0:X1] = (A[..., :3] * al + base * (1 - al)).astype(np.uint8)
    im[capm] = cap[capm]
Image.fromarray(im).save(a.out)
print('panel', x0, y0, x0 + 2 * H, yb)
