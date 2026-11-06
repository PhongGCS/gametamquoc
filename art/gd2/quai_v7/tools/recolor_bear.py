"""Tô lại Gấu Nâu (quai_v1b) -> Gấu Tuyết Bắc địa (lông trắng ngà / xám bạc, bóng #8C8579). 0 credit.
Giữ nguyên hình -> dùng nguyên spec rig mon_gau_nau của quai_v1b."""
from pathlib import Path
import numpy as np
from PIL import Image
SRC = Path(__file__).resolve().parents[2] / "quai_v1b/work/rgba"
OUT = Path(__file__).resolve().parents[1] / "work/rgba"
# độ sáng (gấu nâu) -> màu mới
ANCH = [(50, (110, 103, 94)), (68, (140, 133, 121)), (85, (216, 210, 196)), (105, (232, 225, 210)), (130, (239, 232, 216)),
        (180, (246, 241, 230)), (230, (250, 247, 240))]
for d, f in (("down", "gau_nau_down_v1.png"), ("side", "gau_nau_side_v1.png"), ("up", "gau_nau_up_v3.png")):
    im = np.asarray(Image.open(SRC / f).convert("RGBA")).astype(float)
    rgb, a = im[..., :3], im[..., 3]
    L = rgb.mean(-1)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    warm = (r > b + 12) & (r >= g)                       # nâu / be / vàng (lông, mõm, móng)
    fur = (a > 0) & warm & (L > 48)
    new = rgb.copy()
    xs = [p for p, _ in ANCH]
    for c in range(3):
        new[..., c] = np.where(fur, np.interp(L, xs, [col[c] for _, col in ANCH]), rgb[..., c])
    Image.fromarray(np.dstack([new, a]).clip(0, 255).astype(np.uint8)).save(OUT / f"gau_tuyet_{d}_v1.png")
    print(d, int(fur.sum()))
