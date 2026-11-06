"""FIX56/icon/tools/lam.py <tên>... — tỉ lệ px lam (hue 190–250°, sat > 0,2) trên icon, trước -> sau (trừ viền #2A1A12)."""
import colorsys, sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parents[1]
def lam(p):
    a = np.asarray(Image.open(p).convert("RGBA")); op = a[..., 3] > 0
    px = a[op][:, :3]; px = px[~np.all(px == (0x2A, 0x1A, 0x12), 1)]
    hs = np.array([colorsys.rgb_to_hsv(*(q / 255)) for q in px])
    return ((hs[:, 0] * 360 > 190) & (hs[:, 0] * 360 < 250) & (hs[:, 1] > 0.2)).mean() * 100
for n in sys.argv[1:]:
    print(f"{n}: lam {lam(H/'before'/f'{n}.png'):.1f}% -> {lam(H/'out'/f'{n}.png'):.1f}%")
