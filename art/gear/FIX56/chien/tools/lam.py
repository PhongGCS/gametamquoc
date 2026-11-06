"""FIX56/chien/tools/lam.py [dir_client] — % px "lam" (hue 190–250°, sat > 0,2) trên vùng giáp+mũ ở 1x idle#0, P5 chien nam/nữ.
Vùng = điểm đục (alpha>40) của ghép giáp+mũ, trừ da (cam/da) và lòng trắng mắt."""
import colorsys, sys
from pathlib import Path
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parents[4]
C = Path(sys.argv[1]) if len(sys.argv) > 1 else A.parent / "client/assets/sprites"
for g, hs in (("nam", ""), ("nu", "_nu")):
    row = []
    if not (C / f"hero_chien_{g}_p5_down.png").exists():
        continue
    for d in ("down", "side", "up"):
        im = Image.open(C / f"hero_chien_{g}_p5_{d}.png").convert("RGBA").crop((0, 0, 128, 128))
        hm = Image.open(C / f"helm_chien_p5{hs}_{d}.png").convert("RGBA").crop((0, 0, 128, 128))
        im.alpha_composite(hm)
        a = np.asarray(im).astype(float)
        op = a[..., 3] > 40
        rgb = a[..., :3] / 255
        hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb[op]])
        h, s = hsv[:, 0] * 360, hsv[:, 1]
        lam = (h >= 190) & (h <= 250) & (s > 0.2)
        row.append(f"{d} {100 * lam.mean():.1f}%")
    print(f"chien_{g}_p5: " + " · ".join(row))
