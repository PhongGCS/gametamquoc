"""frozen_banner.py — cờ Viên (袁) đông cứng: lấy prop_banner_vien (GĐ2 map_v3, chữ font OFL sẵn) -> mũ tuyết trên đỉnh cột/xà/mép trên vải,
nhũ băng dưới mép vải và dưới xà, tuyết đọng trên đá chân cờ, vệt sương giá trên vải. Tĩnh (cờ đóng băng, không _anim). 0 credit."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ye_walls as Y  # noqa
hx = Y.hx
a = np.asarray(Image.open(Y.X.CL / "prop_banner_vien.png").convert("RGBA")).copy()
op = a[..., 3] > 0
m = Y.top_cap(a, 7, 1.5, period_x=256, seed=21) | Y.stone_top(a, 6)
red = Y.is_any(a, [hx(c) for c in ("B8322A", "D9433A", "8E2A20", "A8291F")])
a = Y.paint_snow(a, m, period_x=256, seed=22)
# sương giá: vài vệt chéo sáng trên vải đỏ
yy, xx = np.mgrid[0:256, 0:256]
frost = red & (((xx + yy) % 23) == 0) & (((xx * 7 + yy) % 5) < 3)
a[frost, :3] = hx("D9433A")
yel = Y.is_any(a, [hx(c) for c in ("D4A537", "E0B23A", "C9962A", "E8C547")])
a[yel & (((xx * 3 + yy * 5) % 29) == 0), :3] = hx("F3DFA8")
im = Image.fromarray(a); d = ImageDraw.Draw(im)
# đống tuyết phủ chân đá
sy = np.nonzero(Y.is_any(np.asarray(im), [hx(c) for c in ("9AA3AD", "7F8287", "5E6670", "C7C3BA", "DCE3EA", "6E6A62", "8C8579", "A39F97")])[200:, :].any(1))[0]
top_st = 200 + (sy.min() if len(sy) else 30)
d.chord((98, top_st + 6, 158, top_st + 26), 180, 360, fill=hx("EFE8D8"), outline=hx("2A1A12"))
d.arc((106, top_st + 9, 130, top_st + 16), 200, 300, fill=hx("FFFFFF"))
# nhũ băng dưới mép vải: tìm đáy vải đỏ mỗi cột
cols = np.nonzero(red.any(0))[0]
x0, x1 = cols.min(), cols.max()
for i, x in enumerate(range(x0 + 4, x1 - 2, 9)):
    ys = np.nonzero(op[:, x] & (np.arange(256) < 180))[0]
    if not len(ys): continue
    yb = ys.max(); L = 7 + (i * 5) % 7
    d.polygon([(x - 3, yb - 1), (x + 3, yb - 1), (x, yb + L)], fill=hx("DCE3EA"), outline=hx("2A1A12"))
a = np.asarray(im).copy()
a[..., :3] = Y.X.snap_to_palette(a[..., :3], a[..., 3], Y.X.PAL); a[..., 3] = np.where(a[..., 3] > 0, 255, 0)
Image.fromarray(a).save("sprites/prop_ye_banner_vien_frozen.png")
ys, xs = np.nonzero(a[..., 3] > 0); print("bbox", xs.min(), ys.min(), xs.max(), ys.max())
