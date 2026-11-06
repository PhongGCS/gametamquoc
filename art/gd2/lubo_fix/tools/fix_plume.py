"""
Lữ Bố — vẽ lại lông trĩ (0 credit). Đọc work/rgba/lb_<dir>_v1.png, ghi lb_<dir>_v2.png.

1. Xoá lông trĩ cũ (dải dày 2 sợi, nhìn như 4 cọng): mọi điểm trong đa giác PLUME_* của spec cũ.
2. Vẽ 2 cọng mảnh cong (đường Bezier thuôn, vạch ngang kiểu lông trĩ), nằm SAU mũ.
   Lông vẽ bằng MÀU ĐÁNH DẤU (G cao, R = 0; B = vạch) -> tools/assemble.py nhận ra, tô lại đỏ/vạch vàng
   và chỉ nới viền ngoài 1 px (1x) thay vì 2 px, để cọng lông giữ mảnh ở 1x.
3. Side: phóng to mũ kim quan ×1.3 quanh đáy mũ (AD: mũ ở side hơi nhỏ).

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/gd2/lubo_fix/tools/fix_plume.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

B = Path(__file__).resolve().parents[1]
RG = B / "work/rgba"
SS = 3                                     # vẽ siêu mẫu rồi thu nhỏ (khử răng cưa)
BASE = (0, 255, 0)                         # màu đánh dấu: thân lông
BAR = (0, 255, 200)                        # màu đánh dấu: vạch

PLUME_L = [(150, 55), (415, 55), (415, 245), (300, 270), (292, 420), (268, 545), (150, 545)]
PLUME_R = [(745, 55), (485, 55), (485, 245), (600, 270), (608, 420), (632, 545), (745, 545)]
PLUME_S = [(0, 50), (472, 50), (472, 150), (345, 188), (262, 208), (255, 320), (160, 470), (150, 545), (0, 545)]


def bez(p, n=400):
    t = np.linspace(0, 1, n)[:, None]
    p = np.array(p, float)
    return ((1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3]), t[:, 0]


def draw_plume(size, ctrl, w0, w1, gain=255, period=27, bar=10):
    """Cọng lông: Bezier bậc 3, bề rộng w0 (gốc) -> w1 (ngọn), vạch ngang mỗi `period` px."""
    W, H = size
    im = Image.new("RGBA", (W * SS, H * SS))
    d = ImageDraw.Draw(im)
    pts, t = bez(ctrl)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    for (x, y), tt, s in zip(pts, t, seg):
        r = (w0 + (w1 - w0) * tt ** 0.8) / 2 * SS
        c = BAR if (s % period) < bar and 0.08 < tt < 0.97 else BASE
        c = (c[0], gain, c[2] * gain // 255)
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=c + (255,))
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255                     # thu nhỏ có nhân alpha
    sm = np.asarray(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W, H), Image.BOX)).astype(np.float32)
    al = np.asarray(Image.fromarray(np.asarray(im)[..., 3]).resize((W, H), Image.BOX)).astype(np.float32)
    sm[..., :3] = np.where(al[..., None] > 0, sm[..., :3] * 255 / np.maximum(al[..., None], 1), 0)
    sm[..., 3] = al
    return Image.fromarray(sm.clip(0, 255).astype(np.uint8))


def erase(src, polys):
    m = Image.new("L", src.size, 0)
    for p in polys:
        ImageDraw.Draw(m).polygon(p, fill=255)
    a = np.asarray(src).copy()
    a[np.asarray(m) > 0] = 0
    return Image.fromarray(a)


def clean(im):
    """Bỏ mẩu lông cũ còn sót (mảnh rời nhỏ ngoài đa giác)."""
    from scipy import ndimage
    a = np.asarray(im).copy()
    lab, n = ndimage.label(a[..., 3] > 20, structure=np.ones((3, 3)))
    if n > 1:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        for j, v in enumerate(sz):
            if v < 0.01 * sz.max():
                a[lab == j + 1] = 0
    return Image.fromarray(a)


def mirror(ctrl, W=896):
    return [(W - 1 - x, y) for x, y in ctrl]


# down / up: gốc lông nằm sau chóp mũ (cạnh núm vàng), vươn lên rồi cong ra ngoài, ngọn chúi xuống nhẹ —
# ngọn chỉ tới ngang mũ, không buông xuống vai / thân ngựa.
FRONT_L = [(408, 262), (392, 120), (330, 52), (196, 150)]


def front(d):
    src = Image.open(RG / f"lb_{d}_v1.png").convert("RGBA")
    src = erase(src, [PLUME_L, PLUME_R])
    lay = Image.new("RGBA", src.size)
    for c in (FRONT_L, mirror(FRONT_L)):
        lay.alpha_composite(draw_plume(src.size, c, 13, 5))
    lay.alpha_composite(src)                           # lông nằm SAU mũ
    clean(lay).save(RG / f"lb_{d}_v2.png")


# side: 2 cọng từ sau mũ vươn lên rồi vắt ra sau; cọng xa tối hơn, lệch lên-ra sau một chút.
SIDE_N = [(432, 182), (440, 40), (290, 10), (150, 150)]
SIDE_F = [(452, 172), (470, 45), (350, 18), (225, 120)]
CROWN = [(340, 195), (352, 262), (500, 252), (503, 190), (486, 143), (450, 175), (420, 150), (380, 178), (340, 165)]
CROWN_K, CROWN_PIV = 1.3, (422, 252)


def side():
    src0 = Image.open(RG / "lb_side_v1.png").convert("RGBA")
    # mũ gốc (trước khi xoá lông): cắt theo đa giác bao mũ, chỉ lấy điểm không phải lông cũ
    m = Image.new("L", src0.size, 0)
    ImageDraw.Draw(m).polygon(CROWN, fill=255)
    pm = Image.new("L", src0.size, 0)
    ImageDraw.Draw(pm).polygon(PLUME_S, fill=255)
    a = np.asarray(src0).copy()
    keep = (np.asarray(m) > 0) & (np.asarray(pm) == 0)
    crown = np.zeros_like(a)
    crown[keep] = a[keep]
    crown_im = Image.fromarray(crown)
    W, H = src0.size
    big = crown_im.resize((round(W * CROWN_K), round(H * CROWN_K)), Image.LANCZOS)
    off = (round(CROWN_PIV[0] - CROWN_PIV[0] * CROWN_K), round(CROWN_PIV[1] - CROWN_PIV[1] * CROWN_K))
    src = erase(src0, [PLUME_S])
    lay = Image.new("RGBA", src.size)
    lay.alpha_composite(draw_plume(src.size, SIDE_F, 12, 5, gain=205))
    lay.alpha_composite(draw_plume(src.size, SIDE_N, 13, 5))
    lay.alpha_composite(src)
    top = Image.new("RGBA", src.size)
    top.paste(big, off)
    lay.alpha_composite(top)                           # mũ to phủ lên tóc + gốc lông
    clean(lay).save(RG / "lb_side_v2.png")


if __name__ == "__main__":
    for d in ("down", "up"):
        front(d)
    side()
    print("ok")
