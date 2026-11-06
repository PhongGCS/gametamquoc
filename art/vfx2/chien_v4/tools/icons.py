"""Icon c_1..c_3 (v4: chém lửa) từ tờ Meshy icon/raw_v1.png (3×2, nền xám). Dùng lại hàm của vfx2/icon/make_v2.py.
  uv run -q --python 3.12 --with pillow --with numpy --with scipy python tools/icons.py [c_3=2,1 ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / "icon"))
import make_v2 as V  # noqa: E402  (đã nạp đĩa hệ + bảng màu không tím)

RAW = HERE / "icon" / "raw_v1.png"
# id -> (cột, hàng, lật ngang)
SK = {"c_1": (0, 0, False), "c_2": (1, 0, True), "c_3": (2, 0, False)}
for a in sys.argv[1:]:
    k, v = a.split("=")
    c, r = v.split(",")[:2]
    SK[k] = (int(c), int(r), len(v.split(",")) > 2)


def cell(c, r):
    im = Image.open(RAW).convert("RGB")
    W, H = im.size
    return im.crop((c * W // 3, r * H // 2, (c + 1) * W // 3, (r + 1) * H // 2))


def main():
    out = HERE / "icon" / "out"
    out.mkdir(exist_ok=True)
    for sid, (c, r, flip) in SK.items():
        obj = V.cut(cell(c, r))
        if flip:
            obj = obj[:, ::-1].copy()
        sym = V.add_outer_outline(V.place_round(obj), 3)
        c2, c1 = V.M.finish(V.M.over(V.M.disc(192, "Lửa"), sym), 96)
        Image.fromarray(c2, "RGBA").save(out / f"skill_{sid}@2x.png")
        Image.fromarray(c1, "RGBA").save(out / f"skill_{sid}.png")
    # xem trước: cũ (v2) | mới 2x | 48 px
    old = HERE / "old"
    sheet = Image.new("RGBA", (3 * 460, 220), (34, 26, 22, 255))
    for i, sid in enumerate(SK):
        x = i * 460 + 10
        src = old / f"skill_{sid}.png"
        if not src.exists():
            src = HERE.parents[2] / "client/assets/sprites" / f"skill_{sid}.png"
        sheet.alpha_composite(Image.open(src).convert("RGBA").resize((192, 192), Image.NEAREST), (x, 10))
        new = Image.open(out / f"skill_{sid}.png").convert("RGBA")
        sheet.alpha_composite(new.resize((192, 192), Image.NEAREST), (x + 200, 10))
        sheet.alpha_composite(new.resize((48, 48), Image.LANCZOS), (x + 400, 30))
    sheet.save(HERE / "preview" / "icons.png")
    print("ok", list(SK))


if __name__ == "__main__":
    main()
