"""
art/tools/make_decals.py — cắt tờ decal 2×2 (nền magenta) thành từng decal 256×256 nền trong suốt.

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/tools/make_decals.py \
      <sheet.png> <out_dir> <tên_ô_trên_trái> <tên_trên_phải> <tên_dưới_trái> <tên_dưới_phải>
Tên "-" = bỏ ô đó. Mỗi decal: xoá nền + khử viền hồng (như G1), cắt sát, thu cho vừa 216 px, đặt giữa ô 256,
mép sắc, ép màu bảng §6. Không nới viền ngoài (decal / tileset dùng viền mảnh màu tối của vật liệu, STYLE §4).
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from process_sprite import (palette_from_style_guide, remove_background, resize_premult,  # noqa: E402
                            sharpen_alpha, snap_to_palette)

CELL, FIT = 256, 216


def main():
    sheet, out_dir, *names = sys.argv[1:]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    im = Image.open(sheet).convert("RGB")
    W, H = im.size
    _, pal = palette_from_style_guide()
    for i, name in enumerate(names):
        if name == "-":
            continue
        qx, qy = i % 2, i // 2
        q = im.crop((qx * W // 2, qy * H // 2, (qx + 1) * W // 2, (qy + 1) * H // 2))
        rgb, fg, _ = remove_background(q)
        ys, xs = np.nonzero(fg)
        c = np.dstack([rgb, (fg * 255).astype(np.uint8)])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        # tỉ lệ cố định: góc phần tư 512 của tờ -> ô 256 (giữ kích thước tương đối, sỏi không to hơn đầu người)
        s = min(FIT / c.shape[0], FIT / c.shape[1], 0.5 * 1024 / W)
        w, h = max(1, round(c.shape[1] * s)), max(1, round(c.shape[0] * s))
        small = resize_premult(c, (w, h))
        cell = np.zeros((CELL, CELL, 4), np.uint8)
        cell[(CELL - h) // 2:(CELL - h) // 2 + h, (CELL - w) // 2:(CELL - w) // 2 + w] = small
        cell = sharpen_alpha(cell)
        cell = np.dstack([snap_to_palette(cell[..., :3], cell[..., 3], pal), cell[..., 3]])
        Image.fromarray(cell, "RGBA").save(out / f"decal_{name}.png")
        print(f"decal_{name}.png  nội dung {w}x{h}")


if __name__ == "__main__":
    main()
