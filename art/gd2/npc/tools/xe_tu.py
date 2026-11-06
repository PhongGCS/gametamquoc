"""prop_xe_tu (+ _anim 4 frame: Lư Thực gật / thở dài trong xe tù), 0 credit.
Vào: work/rgba/prop_xe_tu_v2.png (tách nền từ source/raw/prop_xe_tu_v2.png).
Ra: sprites/prop_xe_tu.png (256, pivot giữa đáy cách đáy 8 px) + prop_xe_tu_anim.png (1024×256) + @2x."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from scipy.cluster.vq import kmeans2, vq
H = Path(__file__).resolve().parents[1]
A = H.parents[1]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide, snap_to_palette, resize_premult, add_outer_outline, finish_cell  # noqa
PAL = palette_from_style_guide()[1]
OUT = (0x2A, 0x1A, 0x12)

im = Image.open(H / "work/rgba/prop_xe_tu_v2.png").convert("RGBA")
src = np.asarray(im).copy()
a = src[..., 3]
m = a > 127
# 1) sót magenta trong khe song / nan bánh -> trong suốt nếu là mảng lớn, viền nếu là vệt mảnh
r, g, b = (src[..., i].astype(int) for i in range(3))
mag = m & (r - g > 70) & (b - g > 70)
lab, n = ndimage.label(mag)
for i in range(1, n + 1):
    blob = lab == i
    if blob.sum() > 60:
        src[blob, 3] = 0
    else:
        src[blob, :3] = OUT
print("magenta sót:", int(mag.sum()), "px,", n, "mảng")
a = src[..., 3]; m = a > 127
# 2) làm phẳng màu (trung vị + k-means 32 + ép tâm cụm về §6; da -> #F2C9A0 / #D9A27A)
rgb = np.asarray(Image.fromarray(src[..., :3]).filter(ImageFilter.MedianFilter(5)))
px = rgb[m].astype(np.float64)
rng = np.random.default_rng(0)
cent, _ = kmeans2(px[rng.choice(len(px), min(40000, len(px)), replace=False)], 32, minit="++", seed=1)
lb, _ = vq(px, cent)
cs = snap_to_palette(cent.reshape(1, -1, 3).clip(0, 255).astype(np.uint8), np.full((1, len(cent)), 255, np.uint8), PAL)[0]
for s_, d_ in (((252, 197, 142), (242, 201, 160)), ((232, 150, 104), (217, 162, 122))):
    cs[np.linalg.norm(cent - np.array(s_), axis=1) < 26] = d_
flat = src.copy()
flat[m, :3] = cs[lb]
flat[~m] = 0
# 3) tách đầu: trong đa giác, bỏ màu gỗ (nâu cam bão hoà)
poly = [(370, 60), (665, 60), (665, 330), (640, 395), (580, 420), (560, 446), (400, 446), (385, 400), (370, 330)]
pm = Image.new("L", im.size, 0); ImageDraw.Draw(pm).polygon(poly, fill=255); pm = np.asarray(pm) > 0
fr, fg_, fb = (flat[..., i].astype(int) for i in range(3))
wood = (fr - fb > 55) & (fr > 110) & ~(((fr == 242) & (fg_ == 201)) | ((fr == 217) & (fg_ == 162)))
head = pm & m & ~wood
head = ndimage.binary_opening(head, iterations=1)
lab, n = ndimage.label(head); sz = ndimage.sum(head, lab, range(1, n + 1))
head = lab == (int(np.argmax(sz)) + 1)
head = ndimage.binary_fill_holes(head)
H_rgba = np.zeros_like(flat); H_rgba[head] = flat[head]
# nền sau đầu: phần trong lòng ván (dưới mép sau ván) lan màu gỗ gần nhất, phía trên để trong suốt
base = flat.copy(); base[head] = 0
yy, xx = np.mgrid[0:flat.shape[0], 0:flat.shape[1]]
fillz = head & ((yy > 400) | ((xx > 590) & (yy > 345)))
known = base[..., 3] > 127
_, (iy, ix) = ndimage.distance_transform_edt(~known, return_indices=True)
base[fillz] = base[iy[fillz], ix[fillz]]
PIV = (490, 432)
FR = [(0, 0), (4, -3), (8, 0), (4, 3)]   # (hạ đầu px gốc, nghiêng độ): gật, thở dài, ngẩng
frames = []
for dy, rot in FR:
    h = Image.fromarray(H_rgba).rotate(rot, resample=Image.BICUBIC, center=PIV, translate=(0, dy))
    f = Image.fromarray(base); f.alpha_composite(h)
    frames.append(np.asarray(f))
# 4) đặt vào ô 256 (pivot giữa đáy cách đáy 8 px), cùng tỉ lệ / vị trí mọi frame
al = frames[0][..., 3] > 127
ys, xs = np.nonzero(al)
y0, y1, x0, x1 = 30, ys.max() + 1, xs.min(), xs.max() + 1
C, C2, stroke = 256, 512, 4
s = (146 * 2 - 2 * stroke) / (y1 - ys.min())   # cao 146 px ở 1x: đầu Lư Thực ≈ cỡ đầu NPC / hero (ô 128)
cx = (x0 + x1) / 2
outs1, outs2 = [], []
for fr_ in frames:
    crop = fr_[y0:y1, x0:x1]
    nw, nh = round(crop.shape[1] * s), round(crop.shape[0] * s)
    small = resize_premult(crop, (nw, nh))
    cell = np.zeros((C2, C2, 4), np.uint8)
    left = round(C2 / 2 - (cx - x0) * s); top = (C2 - 16) - stroke - nh
    cell[top:top + nh, left:left + nw] = small
    cell = add_outer_outline(cell, stroke)
    c2, c1 = finish_cell(cell, (C, C))
    outs2.append(c2); outs1.append(c1)
SP = H / "sprites"
Image.fromarray(outs1[0]).save(SP / "prop_xe_tu.png"); Image.fromarray(outs2[0]).save(SP / "prop_xe_tu@2x.png")
Image.fromarray(np.concatenate(outs1, 1)).save(SP / "prop_xe_tu_anim.png")
Image.fromarray(np.concatenate(outs2, 1)).save(SP / "prop_xe_tu_anim@2x.png")
for i, c in enumerate(outs1):
    q = np.nonzero(c[..., 3] > 0)
    edge = c[0].any() or c[-1, :, 3].any() or c[:, 0, 3].any() or c[:, -1, 3].any()
    lab, n = ndimage.label(c[..., 3] > 40, structure=np.ones((3, 3)))
    print(f"frame {i}: bbox x {q[1].min()}-{q[1].max()} y {q[0].min()}-{q[0].max()} đáy {q[0].max()} chạm mép {bool(edge)} mảnh {n}")
gif = []
for c in outs1:
    g = Image.new("RGBA", (C, C), (125, 179, 90, 255)); g.alpha_composite(Image.fromarray(c))
    gif.append(g.resize((C * 2, C * 2), Image.NEAREST).convert("RGB"))
(SP / "preview").mkdir(exist_ok=True)
gif[0].save(SP / "preview/prop_xe_tu_anim.gif", save_all=True, append_images=gif[1:], duration=250, loop=0)
Image.fromarray((head * 255).astype(np.uint8)).save(H / "work/xe_tu_headmask.png")
