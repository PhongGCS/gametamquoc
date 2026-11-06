"""P56/cung/tools/p456.py — ảnh duyệt preview_<hero>_p4p5p6.png: idle#0 / attack#4 × 3 hướng, cột P4 | P5 | P6
(bản render cầm cung cùng phẩm: giáp + mũ + cung), trên nền cỏ; mỗi ô có bản 1x thật và bản phóng 3x.
  uv run --python 3.12 --with pillow --with numpy python gear/P56/cung/tools/p456.py <hero>"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
A = HERE.parents[2]
HERO = sys.argv[1]
_s = importlib.util.spec_from_file_location("s", A / f"rig/specs/hero_{HERO}.py")
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
IDX = {k: i for i, k in enumerate(_m.ANIM_LIST)}
GRASS = (0x7D, 0xB3, 0x5A, 255)
SRC = {"p4": A / "gear/P34/cung/work/godot", "p5": HERE / "work/godot", "p6": HERE / "work/godot"}
picks = [("idle", 0), ("attack", 4)]
K = 3
W = 20 + len(picks) * 3 * (128 * K + 128 + 12)
out = Image.new("RGB", (W, 40 + 3 * (128 * K + 24)), (240, 232, 220))
dr = ImageDraw.Draw(out)
dr.text((6, 4), f"{HERO}: P4 Tinh Cương | P5 Long Văn | P6 Thiên Tướng — mỗi ô: 1x thật + phóng 3x (cầm cung cùng phẩm)", fill=(0, 0, 0))
for i, d in enumerate(("down", "side", "up")):
    y = 30 + i * (128 * K + 24)
    dr.text((6, y), d, fill=(0, 0, 0))
    x = 20
    for an, f in picks:
        for t in ("p4", "p5", "p6"):
            code = f"hero_{HERO}_{t}bow"
            sh = Image.open(SRC[t] / code / f"{code}_{d}.png").convert("RGBA")
            r = IDX[an]
            c = sh.crop((f * 128, r * 128, f * 128 + 128, r * 128 + 128))
            tile = Image.new("RGBA", (128, 128), GRASS)
            tile.alpha_composite(c)
            out.paste(tile.convert("RGB"), (x, y + 14))
            out.paste(tile.resize((128 * K, 128 * K), Image.NEAREST).convert("RGB"), (x + 128 + 4, y + 14))
            dr.text((x, y + 14 + 130), f"{t.upper()} {an}#{f}", fill=(0, 0, 0))
            x += 128 * K + 128 + 12
out.save(HERE / f"preview_{HERO}_p4p5p6.png")
print("ok", HERE / f"preview_{HERO}_p4p5p6.png")
