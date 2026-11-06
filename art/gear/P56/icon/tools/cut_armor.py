"""
gear/P56/icon/tools/cut_armor.py — PHẦN B (0 credit): icon_armor_<hệ>_p{5,6} + icon_helmet_<hệ>_p{5,6}
cắt từ ảnh pro hướng down đã chốt của nhánh giáp: gear/P56/<hệ>/source/raw/<hệ>_nam_p<n>_down_v1.png (chỉ đọc).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/icon/tools/cut_armor.py

- Mũ: phần hình y ≤ hb trong khoảng x (bỏ tên/ống tên của cung); vùng mặt (bao lồi khối da lớn nhất) tô màu lòng mũ tối,
  da rời ngoài mặt (tai) bỏ, cắt ngang ở 42% chiều cao mặt (ngang mắt) -> mũ nhìn thẳng, dải lòng mũ tối thấp.
- Giáp: thân từ cổ (y0) tới mép vạt (y1); dải vai (y0..ys) lấy rộng (vai giáp), dưới ys chỉ lấy khoảng x thân (bỏ tay);
  bỏ da (cổ, bàn tay), giữ khối lớn nhất.
- P5: mặt giáp lam-xám ảnh pro -> tối hơn 22% (nhánh giáp tone P5 "đen tuyền"; ép §6 về #2B2A30 / #4A5A78).
Xử lý như phần A: khử ánh magenta, ô 128 vừa 112, viền 2 px, ép §6, thu 64.
"""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
ART = HERE.parents[3]
sys.path.insert(0, str(ART / "gear/C/tools"))
sys.path.insert(0, str(ART / "tools"))
import make as cm  # noqa: E402
from process_sprite import add_outer_outline, remove_background  # noqa: E402

OUT = HERE.parent / "out"
# (hệ, phẩm): mũ (top, hb, x0, x1), giáp (y0, ys, y1, sx0, sx1 vai, tx0, tx1 thân) — toạ độ ảnh gốc 896×1200
P = {
    ("chien", 5): ((0, 540, 0, 896), (555, 680, 1000, 290, 770, 372, 708)),
    ("chien", 6): ((0, 556, 0, 896), (575, 720, 1005, 250, 760, 305, 652)),
    ("muu", 5): ((0, 500, 0, 896), (548, 705, 1035, 250, 700, 300, 632)),
    ("muu", 6): ((0, 545, 0, 896), (575, 720, 1035, 190, 770, 305, 650)),
    ("cung", 5): ((0, 540, 300, 730), (555, 705, 938, 300, 752, 360, 683)),
    ("cung", 6): ((0, 548, 300, 736), (563, 720, 952, 290, 758, 350, 665)),
}
CUT = 0.42          # phần mặt giữ lại (tính từ đỉnh mặt) trước khi cắt ngang
INSIDE = np.array([43, 35, 33])     # #2B2321 lòng mũ


def load(k, n):
    im = Image.open(ART / f"gear/P56/{k}/source/raw/{k}_nam_p{n}_down_v1.png").convert("RGB")
    rgb, fg, _ = remove_background(im)
    a = np.asarray(im).astype(float) / 255
    mx, mn = a.max(-1), a.min(-1)
    s = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skin = fg & (r > g) & (g > b) & (s > 0.24) & (s < 0.5) & (mx > 0.78) & ((r - g) > 0.07) & ((r - g) < 0.26) & ((g - b) > 0.08)
    return np.asarray(rgb), fg, skin


def largest(m):
    lab, n = ndimage.label(m)
    if n <= 1:
        return m
    sz = ndimage.sum(m, lab, range(1, n + 1))
    return lab == (np.argmax(sz) + 1)


def tight(rgb, m):
    ys, xs = np.nonzero(m)
    a = np.dstack([rgb, (m * 255).astype(np.uint8)])
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def darken(rgba):
    out = rgba.copy()
    rgb = rgba[..., :3].astype(float) / 255
    H = np.array([colorsys.rgb_to_hsv(*p) for p in rgb.reshape(-1, 3)]).reshape(rgb.shape)
    h, s, v = H[..., 0] * 360, H[..., 1], H[..., 2]
    m = (rgba[..., 3] > 0) & (h > 185) & (h < 265) & (s < 0.6)
    new = np.array([colorsys.hsv_to_rgb(hh / 360, ss, vv * 0.78) for hh, ss, vv in zip(h[m], s[m], v[m])])
    if len(new):
        out[m, :3] = (new * 255).round().astype(np.uint8)
    return out


def helmet(k, n):
    rgb, fg, skin = load(k, n)
    top, hb, x0, x1 = P[(k, n)][0]
    box = np.zeros(fg.shape, bool)
    box[top:hb, x0:x1] = True
    face = largest(skin & box)
    ys, xs = np.nonzero(face)
    pts = np.c_[xs, ys]
    hull = pts[ConvexHull(pts).vertices]
    hm = Image.new("L", (fg.shape[1], fg.shape[0]), 0)
    ImageDraw.Draw(hm).polygon([tuple(p) for p in hull], fill=255)
    hullm = ndimage.binary_dilation(np.asarray(hm) > 0, iterations=2) & box
    # cắt ngang tầm mắt (đỉnh mặt + CUT·cao mặt): lòng mũ tối chỉ còn dải thấp, mũ đọc rõ là mũ
    fy = np.nonzero(hullm)[0]
    cut = int(fy.min() + CUT * (fy.max() - fy.min()))
    box[cut:] = False
    hullm &= box
    m = fg & box & ~(skin & ~hullm)
    m = largest(m | hullm)
    rgb = rgb.copy()
    # lòng mũ: tối, đậm dần lên trên (bóng vành)
    yy = np.nonzero(hullm)[0]
    t = (np.arange(fg.shape[0])[:, None] - yy.min()) / max(1, yy.max() - yy.min())
    shade = (INSIDE[None, None, :] * (0.8 + 0.5 * t[..., None])).clip(0, 255)
    shade = np.broadcast_to(shade, rgb.shape)
    rgb[hullm] = shade[hullm].astype(np.uint8)
    return tight(rgb, ndimage.binary_opening(m, iterations=1))


def armor(k, n):
    rgb, fg, skin = load(k, n)
    y0, ys, y1, sx0, sx1, tx0, tx1 = P[(k, n)][1]
    box = np.zeros(fg.shape, bool)
    box[y0:ys, sx0:sx1] = True
    box[ys:y1, tx0:tx1] = True
    m = fg & box & ~ndimage.binary_dilation(skin, iterations=1)
    m = ndimage.binary_fill_holes(largest(ndimage.binary_opening(m, iterations=2)))   # lỗ do hoa văn ngà bị nhận nhầm là da
    return tight(rgb, m)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for (k, n) in P:
        for slot, fn in (("armor", armor), ("helmet", helmet)):
            obj = cm.despill(fn(k, n))
            if n == 5:
                obj = darken(obj)
            cell = add_outer_outline(cm.place(obj, 128, 112), 2)
            c2, c1 = cm.finish(cell, 64)
            name = f"icon_{slot}_{k}_p{n}"
            Image.fromarray(c2, "RGBA").save(OUT / f"{name}@2x.png")
            Image.fromarray(c1, "RGBA").save(OUT / f"{name}.png")
            print(name, obj.shape[:2])


if __name__ == "__main__":
    main()
