"""bridge_broken.py — prop_changban_bridge_broken (0 credit): cắt từ prop_changban_bridge@2x (nano) bằng script.
Đoạn giữa (giữa 2 cột trước) gãy sụp: khoét khe lởm chởm, mép gãy viền tối #2A1A12 + thớ gỗ tươi, 1 mảng mặt cầu
nghiêng cắm xuống suối (bọt quanh chân), 3 tấm ván trôi. Cùng ô 512 / pivot (256,504) với cầu nguyên để thay tại chỗ.
  tools/py tools/bridge_broken.py"""
import random
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import finish_cell  # noqa: E402
from proc_terrain import hexrgb  # noqa: E402
OUTL = hexrgb("#2A1A12") + (255,)
rnd = random.Random(607)
src = Image.open("sprites/prop_changban_bridge@2x.png").convert("RGBA")
a = np.asarray(src).copy()
C = a.shape[0]
WTOP = 950                               # mặt nước (2x)


def zig(x0, ytop, ybot, amp):
    pts = []
    for y in range(ytop, ybot + 1, 14):
        pts.append((x0 + rnd.uniform(-amp, amp), y))
    return pts


L = zig(392, 730, WTOP, 18); R = zig(632, 730, WTOP, 18)
m = Image.new("L", (C, C), 0)
ImageDraw.Draw(m).polygon(L + R[::-1], fill=255)
gap = np.asarray(m) > 0
water = (a[..., 2] > 150) & (a[..., 0] < 140)
cut = gap & ~(water & (np.arange(C)[:, None] > WTOP - 12))
cut[WTOP + 6:] = False
a[cut, 3] = 0
# mép gãy: viền tối 4 px + thớ gỗ tươi 4 px bên trong
op = a[..., 3] > 0
near = ndimage.binary_dilation(cut, iterations=4) & op
a[near] = OUTL
fresh = ndimage.binary_dilation(cut, iterations=9) & op & ~near & ~water
a[fresh, :3] = hexrgb("#C9A66B")
im = Image.fromarray(a)

# mảng mặt cầu gãy nghiêng cắm xuống suối
chunk = src.crop((430, 790, 600, 880))
cm = np.asarray(chunk).copy()
cm[..., 3] = np.where(cm[..., 3] > 0, 255, 0)
chunk = Image.fromarray(cm).rotate(-28, expand=True, resample=Image.NEAREST)
al = np.asarray(chunk)[..., 3] > 0
ring = ndimage.binary_dilation(al, iterations=4) & ~al
c2 = np.asarray(chunk).copy(); c2[ring] = OUTL
chunk = Image.fromarray(c2)
px, py = 512 - chunk.width // 2 - 10, WTOP + 22 - chunk.height
cc = np.asarray(chunk).copy(); cc[WTOP + 18 - py:, :, 3] = 0           # phần chìm dưới nước
im.alpha_composite(Image.fromarray(cc), (px, py))
d = ImageDraw.Draw(im)
# bọt quanh chân mảng gãy + ván trôi
for x0, x1 in [(px - 6, px + chunk.width + 6)]:
    d.ellipse((x0, WTOP + 8, x1, WTOP + 30), fill=OUTL)
    d.ellipse((x0 + 4, WTOP + 11, x1 - 4, WTOP + 27), fill=hexrgb("#8FD0E6") + (255,))
    d.ellipse((x0 + 18, WTOP + 15, x1 - 18, WTOP + 23), fill=hexrgb("#FFFFFF") + (255,))
for x, y, w, ang in [(300, 968, 64, 0), (700, 980, 54, 0), (590, 990, 44, 0)]:
    d.rounded_rectangle((x - 4, y - 4, x + w + 4, y + 16), 6, fill=OUTL)
    d.rounded_rectangle((x, y, x + w, y + 12), 4, fill=hexrgb("#A0703A") + (255,))
    d.line((x + 4, y + 3, x + w - 6, y + 3), fill=hexrgb("#C9A66B") + (255,), width=3)
    d.arc((x - 14, y + 6, x + w + 14, y + 24), 200, 340, fill=hexrgb("#FFFFFF") + (255,), width=3)
# cọc gãy lởm chởm trên 2 đầu cầu (thanh lan can gãy chĩa ra)
for (x, y, dx, dy) in [(396, 772, 30, -22), (628, 776, -32, -18)]:
    d.line((x, y, x + dx, y + dy), fill=OUTL, width=14)
    d.line((x, y, x + dx, y + dy), fill=hexrgb("#8A5A34") + (255,), width=8)
one = finish_cell(np.asarray(im), (512, 512))[1]
ys, xs = np.nonzero(one[..., 3] > 128)
print("bbox", xs.min(), ys.min(), xs.max(), ys.max())
Image.fromarray(one).save("sprites/prop_changban_bridge_broken.png")
im.save("sprites/prop_changban_bridge_broken@2x.png")
