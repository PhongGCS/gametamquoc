"""
gear/P56/muu/tools/compare456.py <nam|nu> — ảnh duyệt P4 | P5 | P6 (idle#0, attack#4 × 3 hướng, cầm quạt cùng phẩm, 1x phóng 3,
nền cỏ) + hàng 1x thật (không phóng) để so độ "xịn" ở kích thước game. Ra gear/P56/muu/preview_muu_<g>_p4p5p6.png.
P4 lấy bản fan của P34/muu; P5/P6 bản fan của nhánh này.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

A = Path(__file__).resolve().parents[4]
g = sys.argv[1]
H = f"muu_{g}"
SRC = {"p4": A / f"gear/P34/muu/{g}/work/godot", "p5": A / f"gear/P56/muu/{g}/work/godot",
       "p6": A / f"gear/P56/muu/{g}/work/godot"}
ROWI = {"idle": 0, "walk": 1, "attack": 2, "cast": 3}
GRASS = (125, 179, 90, 255)
picks = [("idle", 0), ("attack", 4)]
K = 3
cw = 128 * K
W = cw * 6 + 20
canvas = Image.new("RGBA", (W, 30 + cw * 3 + 30 + 128 + 10), (240, 236, 226, 255))
dr = ImageDraw.Draw(canvas)
dr.text((6, 6), f"{H}: P4 Tinh Cuong | P5 Long Van | P6 Thien Tuong  (idle#0, attack#4; giap + mu + quat cung pham)",
        fill=(40, 30, 20, 255))
small = []
for i, d in enumerate(("down", "side", "up")):
    for j, t in enumerate(("p4", "p5", "p6")):
        code = f"hero_{H}_{t}fan"
        sh = Image.open(SRC[t] / code / f"{code}_{d}.png").convert("RGBA")
        for k, (an, f) in enumerate(picks):
            c = sh.crop((f * 128, ROWI[an] * 128, f * 128 + 128, ROWI[an] * 128 + 128))
            t_ = Image.new("RGBA", (128, 128), GRASS)
            t_.alpha_composite(c)
            canvas.alpha_composite(t_.resize((cw, cw), Image.NEAREST), (j * (2 * cw + 10) + k * cw, 24 + i * cw))
            if k == 0:
                small.append(t_)
    dr.text((4, 26 + i * cw), d, fill=(255, 255, 255, 255))
y = 24 + 3 * cw + 24
dr.text((6, y - 18), "1x (kich thuoc game): down P4 P5 P6 | side P4 P5 P6 | up P4 P5 P6", fill=(40, 30, 20, 255))
for n, t_ in enumerate(small):
    canvas.alpha_composite(t_, (n * 130 + (n // 3) * 20, y))
out = A / f"gear/P56/muu/preview_muu_{g}_p4p5p6.png"
canvas.save(out)
print(out)
