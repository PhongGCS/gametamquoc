"""
art/tools/make_wall_corner.py — tháp góc thành (prop_wall_corner, ô 384) ghép từ 2 ảnh đã duyệt, nhìn thẳng mặt tiền.

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/tools/make_wall_corner.py \
      <wall_raw.png> <gate_raw.png> <out_dir>

AI (4 lần thử) luôn vẽ tháp vuông thành khối xoay góc (isometric), nên ghép tay:
  - thân tháp = đoạn tường ngang đã nắn thẳng (cùng chất liệu, cùng răng cưa với prop_wall_town),
    rộng 1.5 đoạn lặp, kéo cao 1.4 lần để to và cao hơn tường -> che được chỗ nối tường ngang / dọc;
  - chòi canh = phần lầu trên cổng thành (prop_gate), thu nhỏ, đặt trên mặt đi:
    lớp sau = mặt đi + gờ sau, lớp giữa = chòi, lớp trước = hàng răng cưa + mặt tường (chân cột khuất sau răng cưa).
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from process_sprite import add_outer_outline, finish_cell, remove_background, resize_premult  # noqa: E402

X0, PERIOD, N = 215, 111, 4          # như tile_wall.py
CELL1, PIVOT = 384, 8
PAV_SCALE = 1.3


def straight_wall(path):
    rgb, fg, _ = remove_background(Image.open(path).convert("RGB"))
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    P = PERIOD * N
    W = P * 3 // 2
    seg = rgba[:, X0 - 60:X0 - 60 + W].copy()
    bottoms = np.array([np.nonzero(seg[:, i, 3] > 127)[0].max() for i in range(W)])
    k, b = np.polyfit(np.arange(W), bottoms, 1)
    for i in range(W):
        seg[:, i] = np.roll(seg[:, i], int(round(b + k * W / 2 - (b + k * i))), axis=0)
    ys = np.nonzero(seg[..., 3].max(1) > 0)[0]
    return seg[ys.min():ys.max() + 1], P


def main():
    wall_raw, gate_raw, out_dir = sys.argv[1:4]
    wall, P = straight_wall(wall_raw)
    s = 2 * 128 / P                                   # cùng tỉ lệ @2x với prop_wall_town
    w2 = round(wall.shape[1] * s)
    h2 = round(wall.shape[0] * s * 1.4)
    body = resize_premult(wall, (w2, h2))
    # chân tháp tối dần như chân tường (tile_wall.polish): 24% dưới cùng ×1.0 -> ×0.64, giữ nét viền
    body = body.astype(float)
    band = round(0.24 * h2)
    for y in range(h2 - band, h2):
        row = (body[y, :, 3] > 0) & (body[y, :, :3].mean(-1) > 70)
        body[y, row, :3] *= 1 - 0.36 * (y - (h2 - band)) / band
    body = body.clip(0, 255).astype(np.uint8)
    # đo trên ảnh gốc: đỉnh răng cưa ở ~20% chiều cao thân, chân chòi đặt ngay sau răng cưa (~21.5%) để cột lộ ra
    cren_y, floor_y = round(0.195 * h2), round(0.215 * h2)

    rgb, fg, _ = remove_background(Image.open(gate_raw).convert("RGB"))
    gate = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    pav = gate[100:350, 400:935]                      # lầu trên cổng (mái 2 tầng + cột)
    ys, xs = np.nonzero(pav[..., 3] > 127)
    pav = pav[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    pw = round(w2 * 0.92 * PAV_SCALE)   # Đợt 3: chòi to 1,3× cho dễ đọc ở 50% (mái chìa ra hai bên thân)
    ph = round(pav.shape[0] * pw / pav.shape[1])
    pav = resize_premult(pav, (pw, ph))

    H2, W2 = 2 * CELL1, 2 * CELL1
    cell = Image.new("RGBA", (W2, H2))
    bx, by = (W2 - w2) // 2, H2 - 2 * PIVOT - h2
    cell.alpha_composite(Image.fromarray(body), (bx, by))
    cell.alpha_composite(Image.fromarray(pav), ((W2 - pw) // 2, by + floor_y - ph))
    front = body.copy()
    front[:cren_y] = 0
    cell.alpha_composite(Image.fromarray(front), (bx, by))
    c = add_outer_outline(np.asarray(cell), 2)
    c2, c1 = finish_cell(c, (CELL1, CELL1))
    out = Path(out_dir)
    Image.fromarray(c2, "RGBA").save(out / "prop_wall_corner@2x.png")
    Image.fromarray(c1, "RGBA").save(out / "prop_wall_corner.png")
    ys = np.nonzero(c1[..., 3].max(1) > 0)[0]
    xs = np.nonzero(c1[..., 3].max(0) > 0)[0]
    print(f"prop_wall_corner: nội dung {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1}, đáy y={ys.max()}, "
          f"răng cưa y={cren_y}")


if __name__ == "__main__":
    main()
