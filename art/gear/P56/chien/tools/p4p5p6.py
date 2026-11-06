"""P56/chien/tools/p4p5p6.py <nam|nu> — ảnh duyệt preview_chien_<g>_p4p5p6.png: idle#0 + attack#3, 3 hướng, cột P4 | P5 | P6
(bản chuẩn Godot có mũ + đao P4, nền cỏ). Trên: phóng 3x nearest; dưới: đúng cỡ 1x (như trong game)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
A = Path(__file__).resolve().parents[4]
g = sys.argv[1]
SRC = {4: A / f"gear/P34/chien/{g}_p4/work/godot/hero_chien_{g}_p4dao/hero_chien_{g}_p4dao_{{d}}.png",
       5: A / f"gear/P56/chien/{g}_p5/work/godot/hero_chien_{g}_p5dao/hero_chien_{g}_p5dao_{{d}}.png",
       6: A / f"gear/P56/chien/{g}_p6/work/godot/hero_chien_{g}_p6dao/hero_chien_{g}_p6dao_{{d}}.png"}
POSES = [("idle#0", 0, 0), ("attack#3", 2, 3)]
DIRS = ("down", "side", "up")
GRASS = (125, 179, 90, 255)
cells = {}
for t, p in SRC.items():
    for d in DIRS:
        sh = Image.open(str(p).format(d=d)).convert("RGBA")
        for name, r, f in POSES:
            cells[(t, d, name)] = sh.crop((f * 128, r * 128, f * 128 + 128, r * 128 + 128))
S, C = 3, 128
cols = [(d, n) for d in DIRS for n, _, _ in POSES]
W = 60 + len(cols) * C * S
H1 = 24 + 3 * C * S
H2 = 24 + 3 * C
out = Image.new("RGBA", (W, H1 + H2 + 10), (240, 236, 226, 255))
dr = ImageDraw.Draw(out)
for ci, (d, n) in enumerate(cols):
    dr.text((60 + ci * C * S + 6, 6), f"{d} {n}", fill=(0, 0, 0))
for ri, t in enumerate((4, 5, 6)):
    dr.text((6, 24 + ri * C * S + C * S // 2), f"P{t}", fill=(0, 0, 0))
    for ci, (d, n) in enumerate(cols):
        bg = Image.new("RGBA", (C, C), GRASS); bg.alpha_composite(cells[(t, d, n)])
        out.paste(bg.resize((C * S, C * S), Image.NEAREST), (60 + ci * C * S, 24 + ri * C * S))
        out.paste(bg, (60 + ci * C * S, H1 + 10 + ri * C))
dr.text((6, H1 + 10), "1x", fill=(0, 0, 0))
o = A / f"gear/P56/chien/preview_chien_{g}_p4p5p6.png"
out.convert("RGB").save(o)
print(o)
