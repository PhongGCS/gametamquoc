"""Đổi khăn vàng trên đầu hoa_cong_o_sao (ảnh nano down) -> khăn vải nâu #5A4632 như ảnh side. Sửa cả rgba + raw (ref cho up)."""
import colorsys, sys
from pathlib import Path
import numpy as np
from PIL import Image
Q = Path(__file__).resolve().parents[1]
YMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 520
for p in (Q / "work/rgba/hoa_cong_o_sao_down_rig.png", Q / "source/raw/hoa_cong_o_sao_down_rig.png"):
    im = np.asarray(Image.open(p).convert("RGBA")).astype(float)
    rgb = im[..., :3] / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    yel = (sat > 0.45) & (r > 0.55) & (g > 0.45) & (b < 0.45) & (np.abs(r - g) < 0.3)
    yel[YMAX:] = False
    v = mx[yel]                                   # giữ sáng/tối: map độ sáng -> ramp nâu
    lo, hi = np.array([58, 44, 32]) / 255, np.array([122, 98, 72]) / 255
    t = np.clip((v - 0.55) / 0.45, 0, 1)[:, None]
    im[..., :3][yel] = (lo + (hi - lo) * t) * 255
    Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(p if p.suffix == ".png" else p)
    print(p.name, int(yel.sum()))
