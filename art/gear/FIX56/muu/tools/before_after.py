"""FIX56/muu/tools/before_after.py <nam|nu> — before_after_p5tone_muu_<g>.png: hàng = hướng down/side/up, cột TRƯỚC | SAU,
mỗi ô: 1x thật (idle#0 + walk#2) và phóng 3x (idle#0), giáp + mũ, trên nền cỏ. Số % lam ghi dưới."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from bluepct import measure  # noqa: E402

F = Path(__file__).resolve().parents[1]
CL = F.parents[3] / "client/assets/sprites"
g = sys.argv[1]
GRASS = (106, 150, 74, 255)
FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 13)


def comp(S, d):
    sh = Image.open(S / f"hero_muu_{g}_p5_{d}.png").convert("RGBA")
    hp = S / (f"helm_muu_p5_{d}.png" if g == "nam" else f"helm_muu_p5_nu_{d}.png")
    hm = Image.open(hp).convert("RGBA")
    c = sh.copy(); c.alpha_composite(hm)
    return c, np.asarray(sh), np.asarray(hm)


W = 128 * 2 + 384 + 30
img = Image.new("RGBA", (W * 2 + 20, 30 + 3 * 410), GRASS)
dr = ImageDraw.Draw(img)
dr.text((10, 8), f"muu {g} P5 — TRƯỚC (đợt 2)", fill=(255, 255, 255, 255), font=FONT)
dr.text((W + 30, 8), f"muu {g} P5 — SAU (FIX56 đen trung tính)", fill=(255, 255, 255, 255), font=FONT)
for col, S in enumerate((F / "before/client", CL)):
    for row, d in enumerate(("down", "side", "up")):
        c, sh, hm = comp(S, d)
        x0, y0 = 10 + col * (W + 20), 30 + row * 410
        img.alpha_composite(c.crop((0, 0, 128, 128)), (x0, y0))
        img.alpha_composite(c.crop((256, 128, 384, 256)), (x0 + 128, y0))
        img.alpha_composite(c.crop((0, 0, 128, 128)).resize((384, 384), Image.NEAREST), (x0 + 256 + 10, y0))
        m = measure(sh, hm)
        dr.text((x0, y0 + 140), f"{d}: lam {m['lam']}% (mép {m['lam_mep']}%)\nviền #3A6EA5 {m['vien3A6EA5']}%\n"
                f"#4A5A78 {m['c4A5A78']}% #374C5A {m['c374C5A']}%", fill=(255, 255, 255, 255), font=FONT)
img.save(F / f"before_after_p5tone_muu_{g}.png")
print("ok", g)
