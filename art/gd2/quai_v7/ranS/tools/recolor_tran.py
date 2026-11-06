"""Tô lại Rắn Đầm Lầy (ran_S) -> Trăn Gấm Thục Sơn: nền nâu ô liu, đốm thoi -> mảng gấm vàng nâu viền nâu tối
+ chấm vàng giữa mảng. 0 credit. Giữ nguyên hình -> dùng lại toạ độ spec mon_ran_dam_lay."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
W = Path(__file__).resolve().parents[1] / "work/rgba"
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)  # noqa: E731
# độ sáng vảy (rắn) -> màu nền mới (nâu ô liu)
ANCH = [(70, hx("#5A4632")), (110, hx("#7A5230")), (140, hx("#8A5A34")), (175, hx("#A0703A"))]
for d in ("side", "down", "up"):
    im = np.asarray(Image.open(W / f"ran_{d}.png").convert("RGBA")).astype(float)
    rgb, a = im[..., :3], im[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    L = rgb.mean(-1)
    op = a > 0
    green = op & (np.abs(r - g) < 45) & (r > b + 25) & (L > 52) & (L < 185)   # vảy ô liu (cả đốm)
    spot = op & (r > g + 8) & (g > b + 10) & (L > 45) & (L < 95)    # đốm thoi nâu
    green = ndimage.binary_closing(green, iterations=2) & op & (L > 52) & (L < 185)
    spot = ndimage.binary_opening(spot, iterations=2)
    new = rgb.copy()
    xs = [p for p, _ in ANCH]
    for c in range(3):
        new[..., c] = np.where(green, np.interp(L, xs, [col[c] for _, col in ANCH]), new[..., c])
    # mảng gấm: phóng to đốm 1 chút, viền nâu tối, lõi vàng, tâm nâu đỏ nhạt
    lab, n = ndimage.label(spot)
    big = ndimage.binary_dilation(spot, iterations=5) & (green | spot)
    rim = big & ~ndimage.binary_erosion(big, iterations=6)
    core = ndimage.binary_erosion(big, iterations=6)
    mid = ndimage.binary_erosion(big, iterations=15)
    new[big] = hx("#2B2321")
    new[core] = hx("#D4A537")
    new[core & ~ndimage.binary_erosion(core, iterations=4) & (np.roll(core, -6, 0) == 0)] = hx("#A87B2E")
    new[mid] = hx("#8A5A34")
    # bụng kem -> kem vàng nhạt cho ấm
    belly = op & (r > 200) & (g > 170) & (b < 190) & (b > 110)
    new[belly] = hx("#EAD9B5")
    Image.fromarray(np.dstack([new, a]).clip(0, 255).astype(np.uint8)).save(W / f"tran_{d}.png")
    print(d, "vảy", int(green.sum()), "đốm", n, "gấm", int(big.sum()))
