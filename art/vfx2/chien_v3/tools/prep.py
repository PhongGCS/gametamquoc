"""dragon_fly2.png (nền trắng) -> source/cut_dragon_fat.png (RGBA, bỏ nền trắng bằng flood-fill từ mép)."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

D = Path(__file__).resolve().parents[1] / "source"
rgb = np.asarray(Image.open(D / "dragon_fly2.png").convert("RGB")).astype(float)
mn = rgb.min(2)
near = mn > 228
lab, _ = ndimage.label(near)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge))
# lỗ nền kín (khe giữa hàm và vuốt): mảng trắng trung tính lớn
near2 = (mn > 240) & ((rgb.max(2) - mn) < 6)
lab3, n3 = ndimage.label(near2)
for k in range(1, n3 + 1):
    if (lab3 == k).sum() > 200:
        bg |= lab3 == k
# viền khử răng cưa: điểm sát nền, rất nhạt -> bán trong suốt
bgd = ndimage.binary_dilation(bg, iterations=2)
a = (~bg).astype(float)
fringe = bgd & ~bg
whit = np.clip((mn - 200) / 55, 0, 1)
a = np.where(fringe, a * (1 - 0.8 * whit), a)
# bỏ đốm lẻ
lab2, n = ndimage.label(a > 0.5)
sizes = ndimage.sum(np.ones_like(a), lab2, range(1, n + 1))
keep = np.isin(lab2, 1 + np.where(sizes >= 30)[0])
a = a * ndimage.binary_dilation(keep, iterations=2)
ys, xs = np.where(a > 0.05)
y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
out = np.dstack([rgb, a * 255])[y0:y1, x0:x1]
out[..., :3] *= (out[..., 3:4] > 0)
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(D / "cut_dragon_fat.png")
print("bbox", x0, y0, x1, y1, "size", x1 - x0, y1 - y0, "corner", rgb[0, 0], rgb[5, 700])
# xem thử trên nền tối
im = Image.open(D / "cut_dragon_fat.png")
bgim = Image.new("RGBA", im.size, (30, 60, 30, 255)); bgim.alpha_composite(im)
bgim.convert("RGB").save(D / "_check_cut.png")


# ---------------------------------------------------------------- v3b: rồng thân dài (nền đen) -> cut_dragon_long.png
def long_dragon():
    rgb = np.asarray(Image.open(D / "dragon_long.png").convert("RGB")).astype(float)
    mx = rgb.max(2)
    Hh, Ww = mx.shape
    a = np.clip((mx - 18) / 50, 0, 1)
    # vật thể = vùng liền lớn nhất (bỏ nhiễu góc ảnh)
    lab, n = ndimage.label(mx > 30)
    sizes = ndimage.sum(np.ones_like(mx), lab, range(1, n + 1))
    big = np.isin(lab, 1 + np.where(sizes >= 400)[0])
    big[:40, :40] = False
    keep = ndimage.binary_dilation(big, iterations=3)
    # lấp lỗ tối bên trong (viền đỏ sẫm, khe miệng) để thân đặc
    cl = ndimage.binary_closing(big, iterations=2)
    holes = ndimage.binary_fill_holes(cl) & ~cl
    hl, hn = ndimage.label(holes)
    hs = ndimage.sum(np.ones_like(mx), hl, range(1, hn + 1))
    solid = cl | np.isin(hl, 1 + np.where(hs < 250)[0])
    a = np.maximum(a * keep, ndimage.binary_erosion(solid, iterations=1) * 1.0)
    ys, xs = np.where(a > 0.05)
    y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
    # màu: nền đen ~ premult -> bỏ nhân ở viền mờ
    un = np.where(a[..., None] > 0.02, np.clip(rgb / np.maximum(np.maximum(a, 0.35)[..., None], 1e-3), 0, 255), 0)
    out = np.dstack([un, a * 255])[y0:y1, x0:x1]
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(D / "cut_dragon_long.png")
    print("long bbox", x0, y0, x1, y1, "size", x1 - x0, y1 - y0)
    im = Image.open(D / "cut_dragon_long.png")
    bgim = Image.new("RGBA", im.size, (60, 120, 60, 255)); bgim.alpha_composite(im)
    bgim.convert("RGB").save(D / "_check_long.png")


long_dragon()
