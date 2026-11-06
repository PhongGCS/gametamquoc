"""
gear/P56/weapon/tools/weapon_p56.py — cắt 4 món (A_p5, A_p6, B_p5, B_p6 trái->phải) + xuất như nhánh A (weapon_a.export).

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/weapon/tools/weapon_p56.py <raw.png> <loaiA> <loaiB>

Dùng nguyên TYPES/height_frac/grip_frac/ô 32x112 của gear/A/tools/weapon_a.py (không sửa file A).
Ra: P56/weapon/work/rgba/*.png (độ phân giải gốc), P56/weapon/sprites/weapon_<loai>_p<5|6>{.png,@2x.png,.json}.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[4]          # art/
sys.path.insert(0, str(A / "gear/A/tools"))
import weapon_a  # noqa: E402
from process_sprite import remove_background  # noqa: E402

W = A / "gear/P56/weapon"


def main():
    raw, la, lb = sys.argv[1:4]
    rgb, fg, bg = remove_background(Image.open(raw).convert("RGB"))
    print("nền", bg)
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    work = W / "work/rgba"
    out = W / "sprites"
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    for piece, (loai, tier) in zip(weapon_a.split4(rgba), [(la, "p5"), (la, "p6"), (lb, "p5"), (lb, "p6")]):
        Image.fromarray(piece).save(work / f"weapon_{loai}_{tier}.png")
        weapon_a.export(piece, loai, tier, out)


if __name__ == "__main__":
    main()
