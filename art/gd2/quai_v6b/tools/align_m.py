"""Căn ảnh sửa (nano) về đúng khung ảnh rig gốc để dùng lại đường cắt bộ phận.
  python tools/align.py <new_rgba> <ref_rgba> <out_rgba>
Tìm scale + dịch (s, dx, dy) tối đa IoU mặt nạ phần THÂN (dưới 40% trên của bbox gốc — bỏ mũ/chùm lông đã đổi)."""
import sys
import numpy as np
from PIL import Image
new, ref, out = sys.argv[1:4]
maskf = sys.argv[4] if len(sys.argv) > 4 else new   # quai_v6b: ảnh mặt nạ để chấm IoU (bỏ áo choàng da báo)
N = Image.open(new).convert("RGBA")
NM = Image.open(maskf).convert("RGBA")
R = np.asarray(Image.open(ref).convert("RGBA"))[..., 3] > 127
ys, xs = np.nonzero(R)
y0, y1 = ys.min(), ys.max()
cut = int(y0 + 0.40 * (y1 - y0))
Rb = R.copy(); Rb[:cut] = False
H, W = R.shape
nb = np.asarray(NM)[..., 3] > 127
nys, nxs = np.nonzero(nb)
def place(s, dx, dy, im=N, resample=Image.NEAREST):
    # điểm ảnh mới (x,y) -> (x*s+dx, y*s+dy) trong khung ref
    return im.transform((W, H), Image.AFFINE, (1 / s, 0, -dx / s, 0, 1 / s, -dy / s), resample=resample)
def score(s, dx, dy):
    m = np.asarray(place(s, dx, dy, NM.getchannel("A")))>127
    m[:cut] = False
    return (m & Rb).sum() / max(1, (m | Rb).sum())
# khởi tạo: khớp đáy chân + giữa thân
s0 = (y1 - cut) / max(1, nys.max() - (nys.min() + 0.40 * (nys.max() - nys.min())))  # gần đúng, tinh chỉnh bên dưới
s0 = 1.0 if abs(s0 - 1) < 0.08 else s0
best = (0, s0, 0, 0)
for s in np.linspace(s0 - 0.06, s0 + 0.06, 13):
    dx0 = xs.mean() - s * nxs.mean(); dy0 = y1 - s * nys.max()
    for dx in range(-12, 13, 3):
        for dy in range(-12, 13, 3):
            sc = score(s, dx0 + dx, dy0 + dy)
            if sc > best[0]: best = (sc, s, dx0 + dx, dy0 + dy)
sc, s, dx, dy = best
for step in (1.0, 0.5):
    for ds in (-0.005, 0, 0.005):
        for ddx in (-step, 0, step):
            for ddy in (-step, 0, step):
                v = score(s + ds, dx + ddx, dy + ddy)
                if v > sc: sc, s, dx, dy = v, s + ds, dx + ddx, dy + ddy
place(s, dx, dy, resample=Image.BICUBIC).save(out)
print(f"{new} -> s={s:.4f} dx={dx:.1f} dy={dy:.1f} IoU thân={sc:.4f}")
