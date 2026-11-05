"""
art/tools/fix_armor.py — vẽ lại tấm giáp: bỏ hoa văn caro nhỏ, thay bằng hàng vảy to 2 tông.

  uv run --python 3.12 --with pillow --with numpy --with scipy \
    python art/tools/fix_armor.py <in.png> <out.png> [--scale-w 0.075] [--scale-h 0.055] [--debug mask.png]

Tấm giáp = vùng màu đỏ (hue đỏ, bão hoà cao) có chứa nét lưới đỏ thẫm. Tay áo vải đỏ trơn
(không có lưới) được giữ nguyên. Kích thước vảy tính theo chiều cao nhân vật (mặc định
rộng 7.5%, cao 5.5% → ở 1x khoảng 7×5 px), đủ to để không nhấp nháy khi animate.

Mỗi vảy: thân màu nền #B8322A, mép dưới cong một dải bóng (tông tối theo STYLE §5),
cách nhau bằng nét trong màu tối. Hàng trên đè hàng dưới, các hàng so le nửa vảy.
"""

import argparse
import colorsys

import numpy as np
from PIL import Image
from scipy import ndimage

BASE = np.array([0xB8, 0x32, 0x2A], float)


def shade(rgb, amount=0.75, hue_shift=-15):
    h, l, s = colorsys.rgb_to_hls(*(rgb / 255))
    return np.array(colorsys.hls_to_rgb((h + hue_shift / 360) % 1, l * amount, s)) * 255


SHADE = shade(BASE)
LINE = shade(SHADE, 0.62, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--scale-w", type=float, default=0.075)
    ap.add_argument("--scale-h", type=float, default=0.055)
    ap.add_argument("--min-grid", type=float, default=0.04, help="tỉ lệ nét lưới tối thiểu để coi là tấm giáp")
    ap.add_argument("--close", type=int, default=4, help="độ rộng nét lưới tối đa cần lấp (px/2)")
    ap.add_argument("--debug")
    a = ap.parse_args()

    a_close = a.close
    img = np.asarray(Image.open(a.inp).convert("RGB")).astype(float)
    H, W, _ = img.shape
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    mx, mn = img.max(-1), img.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    redish = (r == mx) & (g < 0.40 * r) & (b < 0.40 * r + 6)
    base = redish & (sat > 0.55) & (mx > 72)  # thân tấm đỏ (#8E2620…)
    # Lấp nét lưới mảnh nằm kẹp giữa 2 mảng đỏ; viền ngoài / viền đồng chỉ giáp đỏ 1 phía nên không bị lấp.
    closed = ndimage.binary_closing(base, structure=ndimage.generate_binary_structure(2, 1), iterations=a_close)
    darkred = redish & (sat > 0.5)
    grid = closed & ~base & darkred
    closed = base | grid

    lab, n = ndimage.label(closed, structure=np.ones((3, 3)))
    plates = np.zeros_like(closed)
    for i in range(1, n + 1):
        comp = lab == i
        area = comp.sum()
        if area < 0.002 * H * W:
            continue
        if grid[comp].sum() / area >= a.min_grid:
            plates |= comp

    # Lấp lỗ nhỏ còn sót (giao điểm lưới dày) nếu điểm đó là đỏ thẫm
    darkred = redish & (sat > 0.5)
    holes = ndimage.binary_fill_holes(plates) & ~plates
    hl, hn = ndimage.label(holes)
    if hn:
        sizes = ndimage.sum(holes, hl, range(1, hn + 1))
        dr = ndimage.sum(darkred, hl, range(1, hn + 1))
        keep = [i + 1 for i in range(hn) if sizes[i] < 0.0004 * H * W and dr[i] / sizes[i] > 0.5]
        plates |= np.isin(hl, keep)

    # Làm mượt mép mask (bỏ răng cưa ở chỗ tấm giáp giáp viền)
    sm = ndimage.gaussian_filter(plates.astype(float), 2.0) > 0.5
    plates = sm & ndimage.binary_dilation(plates, iterations=1)

    magenta = (r > 150) & (b > 150) & (g < 110)
    ys, xs = np.nonzero(~magenta)
    fig_h = ys.max() - ys.min()
    sw, sh = a.scale_w * fig_h, a.scale_h * fig_h
    line_w = max(2.0, 0.006 * fig_h)

    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    row = np.floor(yy / sh)
    v = yy / sh - row
    off = (row % 2) * 0.5
    u = (xx / sw + off) % 1.0
    edge_v = 0.62 + 0.38 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))  # mép dưới cong của vảy
    lw_v = line_w / sh
    out = img.copy()
    col = np.broadcast_to(BASE, img.shape).copy()
    band = (v > edge_v - 0.30) & (v <= edge_v)
    col[band] = SHADE
    line = np.abs(v - edge_v) < lw_v / 2
    # nét dọc giữa 2 vảy (phần trên mép cong)
    lu = lw_v * sh / sw
    vline = ((u < lu / 2) | (u > 1 - lu / 2)) & (v < edge_v)
    col[line | vline] = LINE
    out[plates] = col[plates]

    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(a.out)
    if a.debug:
        dbg = img.copy()
        dbg[plates] = [0, 255, 0]
        dbg[grid] = [255, 255, 0]
        Image.fromarray(dbg.astype(np.uint8)).save(a.debug)
    print(f"tấm giáp: {plates.sum()} px; vảy {sw:.0f}x{sh:.0f}px (ảnh {W}x{H}, nhân vật cao {fig_h}px)")


if __name__ == "__main__":
    main()
