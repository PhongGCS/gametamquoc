"""
art/tools/tile_wall.py — prop tường thành lặp ngang liền mép (prop_wall_town).

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/tools/tile_wall.py \
      <raw.png> <out_dir> --x0 215 --period 111 --n 4 [--overlap 48]

Cách làm:
  1. Xoá nền magenta (như G1), cắt 1 đoạn giữa tường dài đúng n chu kỳ răng cưa (bỏ đầu trái và mặt bên phải).
  2. Nắn thẳng: dời từng cột theo đường đáy tường (ảnh AI hơi dốc) cho đáy nằm ngang.
  3. Làm liền mép ngang: trộn dải `overlap` px đầu đoạn với phần nối tiếp ngay sau đoạn (răng cưa cùng pha).
  4. Lặp 5 lần, thu về @2x (mỗi đoạn 256 px), viền ngoài, ép màu §6, ra 1x rồi cắt 3 đoạn giữa
     -> ô 384×384 (1x) / 768×768 (@2x), tường phủ kín bề ngang, đáy cách đáy ô 8 px.
Ghép các ô sát nhau theo bước 384 px (1x) là liền.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from process_sprite import add_outer_outline, finish_cell, remove_background, resize_premult  # noqa: E402

CELL1, CHUNK1, PIVOT = 384, 128, 8


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("out_dir")
    ap.add_argument("--x0", type=int, required=True)
    ap.add_argument("--period", type=float, required=True)
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--overlap", type=int, default=48)
    ap.add_argument("--name", default="prop_wall_town")
    a = ap.parse_args()

    rgb, fg, _ = remove_background(Image.open(a.raw).convert("RGB"))
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)]).astype(float)
    P = round(a.period * a.n)
    x0, L = a.x0, a.overlap
    seg = rgba[:, x0:x0 + P + L].copy()

    # 2. nắn thẳng theo đường đáy
    bottoms = np.array([np.nonzero(seg[:, i, 3] > 127)[0].max() for i in range(seg.shape[1])])
    k, b = np.polyfit(np.arange(len(bottoms)), bottoms, 1)
    target = b + k * (P / 2)
    for i in range(seg.shape[1]):
        seg[:, i] = np.roll(seg[:, i], int(round(target - (b + k * i))), axis=0)

    # 3. liền mép ngang (trộn trên màu nhân alpha)
    pm = seg.copy()
    pm[..., :3] *= pm[..., 3:4] / 255
    out = pm[:, :P].copy()
    w = np.linspace(0, 1, L)[None, :, None]
    out[:, :L] = pm[:, P:P + L] * (1 - w) + pm[:, :L] * w
    a_ = out[..., 3:4]
    out[..., :3] = np.where(a_ > 0, out[..., :3] * 255 / np.maximum(a_, 1e-6), 0)

    ys = np.nonzero(out[..., 3].max(1) > 0)[0]
    chunk = out[ys.min():ys.max() + 1].clip(0, 255).astype(np.uint8)

    # 4. lặp 5, thu về @2x
    strip = np.tile(chunk, (1, 5, 1))
    s = 2 * CHUNK1 / P
    h2 = round(chunk.shape[0] * s)
    small = resize_premult(strip, (5 * 2 * CHUNK1, h2))
    cell = np.zeros((2 * CELL1, 5 * 2 * CHUNK1, 4), np.uint8)
    top = 2 * CELL1 - 2 * PIVOT - h2
    cell[top:top + h2] = small
    cell = add_outer_outline(cell, 2)
    c2, c1 = finish_cell(cell, (5 * CHUNK1, CELL1))
    c2 = c2[:, 2 * CHUNK1:2 * CHUNK1 + 2 * CELL1]
    c1 = c1[:, CHUNK1:CHUNK1 + CELL1]
    outd = Path(a.out_dir)
    Image.fromarray(c1, "RGBA").save(outd / f"{a.name}.png")
    Image.fromarray(c2, "RGBA").save(outd / f"{a.name}@2x.png")
    edge = np.abs(c1[:, 0].astype(int) - c1[:, -1].astype(int)).mean()
    inner = np.abs(np.diff(c1.astype(int), axis=1)).mean()
    print(f"{a.name}: cao {h2 // 2}px, độ dốc đã nắn {k * P:.1f}px/đoạn, đường nối ngang {edge / inner:.2f}")


if __name__ == "__main__":
    main()
