"""Tô lại Sói Xám -> Chó Săn Tây Lương (lông vàng nâu, lưng nâu sẫm, vòng cổ da đỏ đinh đồng). 0 credit.
Giữ nguyên hình / đường cắt của sói -> dùng nguyên spec rig mon_soi_xam."""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

W = Path(__file__).resolve().parents[1] / "work/rgba"
# mốc độ sáng (của sói) -> màu mới
ANCH = [(60, (74, 40, 26)), (95, (107, 58, 34)), (130, (160, 112, 58)), (165, (196, 146, 86)), (205, (234, 215, 189)),
        (226, (240, 228, 205))]
COLLAR = {
    "side": [(690, 300), (690, 395), (728, 462), (800, 496), (880, 497), (958, 522)],
    "down": [(322, 512), (420, 588), (512, 604), (604, 588), (702, 512)],
    "up": [(306, 488), (404, 458), (512, 448), (620, 458), (718, 488)],
}
STUDS = {"side": [(690, 330), (705, 425), (760, 480), (840, 497), (915, 508)],
         "down": [(372, 556), (450, 597), (512, 604), (574, 597), (652, 556)],
         "up": [(355, 472), (450, 452), (512, 448), (574, 452), (668, 472)]}


def lerp_map(L):
    xs = [a for a, _ in ANCH]
    out = np.zeros(L.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(L, xs, [col[c] for _, col in ANCH])
    return out


for d in ("side", "down", "up"):
    im = np.asarray(Image.open(W / f"soi_xam_{d}_v1.png").convert("RGBA")).astype(float)
    rgb, a = im[..., :3], im[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    L = rgb.mean(-1)
    fur = (a > 0) & (sat < 0.16) & (L > 62) & (L < 228)
    new = rgb.copy()
    new[fur] = lerp_map(L[fur])
    # vòng cổ: dải da đỏ, viền tối, đinh đồng — chỉ vẽ trong thân (điểm đã có màu)
    H, Wd = a.shape
    m = Image.new("L", (Wd, H), 0)
    dr = ImageDraw.Draw(m)
    dr.line(COLLAR[d], fill=255, width=40, joint="curve")
    band = (np.asarray(m) > 0) & (a > 127)
    inner = ndimage.binary_erosion(band, iterations=7)
    new[band] = (42, 26, 18)
    new[inner] = (142, 59, 50)
    lit = inner & ~np.roll(inner, -10, 0)        # nửa trên sáng hơn
    new[inner & np.roll(inner, 12, 0)] = (142, 59, 50)
    new[inner & ~np.roll(inner, 12, 0)] = (184, 80, 64)
    s = Image.fromarray(np.dstack([new, a]).clip(0, 255).astype(np.uint8))
    ds = ImageDraw.Draw(s)
    for (x, y) in STUDS[d]:
        if a[y, x] > 127:
            ds.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(42, 26, 18, 255))
            ds.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(201, 135, 58, 255))
            ds.ellipse([x - 4, y - 5, x, y - 1], fill=(243, 223, 168, 255))
    s.save(W / f"cho_san_{d}_v1.png")
    print(d, "lông", int(fur.sum()), "vòng cổ", int(band.sum()))
