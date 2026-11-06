"""FIX56/cung/tools/before_after.py — before_after_p5tone_<hero>.png: hàng = down/side/up × (idle#0, attack#4),
cột TRƯỚC | SAU (giáp + mũ P5), mỗi ô: 1x thật + phóng 3x, nền cỏ.   python before_after.py <hero>"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image, ImageDraw

F = Path(__file__).resolve().parents[1]
A = F.parents[2]
HERO = sys.argv[1]
_s = importlib.util.spec_from_file_location("s", A / f"rig/specs/hero_{HERO}.py")
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
ROWS = list(_m.ANIM_LIST)
HELM = "helm_cung_p5" + ("_nu" if HERO.endswith("_nu") else "")
SRC = {"TRƯỚC": F / "before/sprites", "SAU": A / "gear/P56/cung/sprites"}
GRASS = (0x7D, 0xB3, 0x5A, 255)
POSES = [("idle", 0), ("attack", 4)]
CW, CH = 128 + 384 + 24, 384 + 8
img = Image.new("RGBA", (90 + 2 * CW, 30 + 6 * CH), (40, 40, 40, 255))
dr = ImageDraw.Draw(img)
try:
    from PIL import ImageFont
    FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 16)
except OSError:
    FONT = None
for ci, k in enumerate(SRC):
    dr.text((90 + ci * CW + 10, 8), k + " (1x | 3x)", fill="white", font=FONT)
ri = 0
for d in ("down", "side", "up"):
    for an, f in POSES:
        r = ROWS.index(an)
        dr.text((6, 30 + ri * CH + 180), f"{d}\n{an}#{f}", fill="white", font=FONT)
        for ci, (k, s) in enumerate(SRC.items()):
            box = (f * 128, r * 128, f * 128 + 128, r * 128 + 128)
            c = Image.open(s / f"hero_{HERO}_p5_{d}.png").convert("RGBA").crop(box)
            c.alpha_composite(Image.open(s / f"{HELM}_{d}.png").convert("RGBA").crop(box))
            bg = Image.new("RGBA", (128, 128), GRASS)
            bg.alpha_composite(c)
            x, y = 90 + ci * CW, 30 + ri * CH
            img.paste(bg, (x, y + 128))
            img.paste(bg.resize((384, 384), Image.NEAREST), (x + 136, y))
        ri += 1
out = F / f"before_after_p5tone_{HERO}.png"
img.convert("RGB").save(out)
print(out)
