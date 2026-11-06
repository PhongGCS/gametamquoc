"""FIX56/cung/tools/lam.py — % px "lam" (hue 190–250°, sat > 0,2) trên vùng giáp + mũ, 1x idle#0 mỗi hướng.
  python lam.py <thư mục sprites> [hero ...]   (mặc định: P56/cung/sprites)"""
import colorsys
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

S = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "P56/cung/sprites"
HEROES = sys.argv[2:] or ["cung_nam", "cung_nu"]


def islam(c):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
    return 190 <= h * 360 <= 250 and s > 0.2


for hero in HEROES:
    helm = "helm_cung_p5" + ("_nu" if hero.endswith("_nu") else "")
    for d in ("down", "side", "up"):
        base = Image.open(S / f"hero_{hero}_p5_{d}.png").convert("RGBA").crop((0, 0, 128, 128))
        hl = Image.open(S / f"{helm}_{d}.png").convert("RGBA").crop((0, 0, 128, 128))
        res = []
        for name, im in (("giáp", np.asarray(base)), ("mũ", np.asarray(hl)),
                         ("giáp+mũ", np.asarray(Image.alpha_composite(base, hl)))):
            px = [tuple(int(v) for v in p[:3]) for p in im[im[..., 3] > 0]]
            lam = [p for p in px if islam(p)]
            res.append(f"{name} {len(lam)}/{len(px)} = {100 * len(lam) / max(len(px), 1):.1f}%")
            if name == "giáp+mũ":
                top = Counter("#%02X%02X%02X" % p for p in lam).most_common(5)
        print(f"{hero} p5 {d}: " + " | ".join(res) + f"  lam top {top}")
