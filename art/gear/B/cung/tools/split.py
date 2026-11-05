"""
B/cung/tools/split.py — tách khăn (lớp "mũ" P1) khỏi đầu cho cung_nam; tổng quát từ gear/tools/split_helm.py (M0).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/B/cung/tools/split.py <phẩm>

Khác M0:
  - mọi điểm da (kể cả tai rời) thuộc mặt / nền, không chỉ mảng da lớn nhất;
  - nét tối (tóc đen sau gáy dưới khăn, viền) chỉ thuộc khăn khi sát lõi khăn ≤ DARK_NEAR px -> tóc gốc ở lại lớp nền;
  - EXTRA: đuôi khăn thò ra ngoài đa giác `head` (vẫn nằm trên phần thân trong rig, lớp lấy bằng hiệu ảnh nên vẫn vào lớp khăn).
Ra work/rgba/cung_nam_<p>_<dir>_{full,face,hair,helmonly}.png.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
A = HERE.parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from tone import tone  # noqa: E402

_s = importlib.util.spec_from_file_location("s", A / "rig/specs/hero_cung_nam.py")
SPEC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(SPEC)
SRC = {"down": "cung_nam_down_rig_v1", "side": "cung_nam_side_rig_v1", "up": "cung_nam_up_rig_v2"}
HELM_CUT = {"down": 548, "side": 545, "up": 550}
DARK_NEAR = 8
EXTRA = {"down": [(740, 270), (845, 270), (845, 398), (740, 398)],
         "side": [(690, 355), (805, 355), (805, 462), (690, 462)], "up": []}
KEEP = {
    "down": [(300, 40), (760, 40), (760, 410), (735, 470), (700, 525), (620, 553), (380, 553), (310, 520)],
    "side": [(280, 40), (760, 40), (760, 430), (740, 470), (700, 540), (600, 552), (400, 552), (280, 520)],
    "up": [(300, 40), (740, 40), (740, 540), (300, 540)],
}


def poly_mask(shape, poly):
    im = Image.new("L", (shape[1], shape[0]), 0)
    if poly:
        ImageDraw.Draw(im).polygon([tuple(map(float, p)) for p in poly], fill=255)
    return np.asarray(im) > 0


def main():
    tier = sys.argv[1]
    for d in ("down", "side", "up"):
        src = np.asarray(Image.open(HERE / f"work/rgba/cung_nam_{tier}_{d}_v1.png").convert("RGBA"))
        src, n_steel, n_trim = tone(src, "cung", steel=False)
        # đáy chân phải trùng gốc chân ảnh rig gốc (pivot 8 px): giày mới vẽ thấp hơn thì dời cả ảnh lên
        feet_y = {"down": 1127, "side": 1111, "up": 1117}[d]
        bot = int(np.nonzero((src[..., 3] > 127).any(1))[0].max())
        if bot > feet_y:
            src = np.roll(src, feet_y - bot, axis=0)
            print(f"   {d}: dời lên {bot - feet_y} px cho đáy = {feet_y}")
        old = np.asarray(Image.open(A / f"buoc2/work/rgba/{SRC[d]}.png").convert("RGBA"))
        H, W = src.shape[:2]
        head = poly_mask(src.shape, next(p for p in SPEC.DIRS[d]["parts"] if p["name"] == "head")["poly"])
        head |= poly_mask(src.shape, EXTRA[d])
        rgb = src[..., :3].astype(float)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        mx, mn = rgb.max(-1), rgb.min(-1)
        sat = (mx - mn) / np.maximum(mx, 1)
        op = src[..., 3] > 0
        yy = np.arange(H)[:, None].repeat(W, 1)
        zone = head & op & (yy < HELM_CUT[d])
        dark = mx < 95
        skin = (r > 165) & (g > 95) & (b > 85) & (r - b > 40) & (r - g > 35) & (mx >= 200) & ~(sat < 0.18) & ~(sat > 0.62)
        eye_white = mn > 215
        sk = zone & (skin | eye_white)
        lab, n = ndimage.label(sk)
        face = sk.copy()
        if n:
            sizes = ndimage.sum(sk, lab, range(1, n + 1))
            big = lab == 1 + np.argmax(sizes)
            if big.sum() > 3000:
                big = ndimage.binary_closing(big, structure=np.ones((3, 3)), iterations=14)
                face |= ndimage.binary_fill_holes(big) & zone
        core = zone & ~face & ~dark
        lab, n = ndimage.label(core)
        if n:
            sizes = ndimage.sum(core, lab, range(1, n + 1))
            core = np.isin(lab, 1 + np.nonzero(sizes > 400)[0])
        if core.any():                      # chỉ giữ mảng khăn lớn (bỏ lông tên ống tên lọt vào vùng đầu)
            lab, n = ndimage.label(ndimage.binary_dilation(core, iterations=6))
            sizes = ndimage.sum(core, lab, range(1, n + 1))
            main = core & np.isin(lab, 1 + np.nonzero(sizes >= 0.05 * sizes.max())[0])
            near = ndimage.binary_dilation(main, iterations=45)       # đuôi khăn rời gần khăn chính
            lab2, n2 = ndimage.label(core)
            core = np.isin(lab2, np.unique(lab2[near & core]))
            core &= lab2 > 0
        dh = ndimage.distance_transform_edt(~core)
        dbg = ndimage.distance_transform_edt(op)            # khoảng cách tới nền trong suốt
        helm = core | (zone & ~face & dark & ((dh <= DARK_NEAR) | ((dbg <= 16) & (dh <= 30))))
        below = op & ((yy >= HELM_CUT[d]) | ~head) & (yy < HELM_CUT[d] + 25) & (dark | (sat < 0.22))
        helm |= below & ndimage.binary_dilation(helm, iterations=8) & ~face
        out = HERE / "work/rgba"
        helm_rgba = src.copy()
        helm_rgba[~helm, 3] = 0
        face_img = src.copy()
        face_img[helm, 3] = 0
        # đốm / nét mờ còn sót trong vùng khăn cũ trên lớp nền: bỏ mảng nhỏ (< 300 px) nằm trong vùng đầu
        lab, n = ndimage.label(face_img[..., 3] > 0)
        if n:
            sizes = ndimage.sum(face_img[..., 3] > 0, lab, range(1, n + 1))
            small = np.isin(lab, 1 + np.nonzero(sizes < 300)[0]) & zone
            face_img[small, 3] = 0
        Image.fromarray(src).save(out / f"cung_nam_{tier}_{d}_full.png")
        Image.fromarray(face_img).save(out / f"cung_nam_{tier}_{d}_face.png")
        Image.fromarray(helm_rgba).save(out / f"cung_nam_{tier}_{d}_helmonly.png")
        keep = poly_mask(src.shape, KEEP[d])
        oh = old.copy()
        oh[~keep, 3] = 0
        hair = Image.fromarray(face_img)
        hair.alpha_composite(Image.fromarray(oh))
        hair.save(out / f"cung_nam_{tier}_{d}_hair.png")
        print(f"{d}: khăn {helm.sum()} px, nền đầu còn {(zone & ~helm).sum()} px; chỉnh tông viền xanh {n_trim} px")


if __name__ == "__main__":
    main()
