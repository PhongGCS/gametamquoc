"""
art/tools/make_wall_v.py — tường thành dọc (mặt Tây / Đông) prop_wall_town_v, ô 128×384 (dải tường 112 px), lặp liền mép theo chiều dọc.

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/tools/make_wall_v.py <out_dir>

Góc nhìn top-down 3/4 (camera nhìn về Bắc, cúi ~35°): tường chạy Bắc–Nam chỉ lộ mặt đi trên đỉnh,
2 mặt bên hướng Đông / Tây không thấy. Vẽ bằng thuật toán, cùng màu và cùng nhịp răng cưa với prop_wall_town
(32 px / răng ở 1x -> 12 răng / 384 px, nên lặp dọc liền tuyệt đối):
  trái  = lan can ngoài: gờ ngói xám xanh + răng cưa (thấy mặt trên sáng và mặt Nam tối);
  giữa  = mặt đi đất nện #DCB17F, vân ngang #B98A5E, dải tối sát lan can (ánh sáng từ trên-trái);
  phải  = gờ thấp phía trong thành.
Bản vẽ là tường TÂY (lan can ngoài ở bên trái). Tường ĐÔNG: lật ngang trong game.
Viền ngoài chỉ ở 2 mép dọc (trên / dưới để hở cho liền mép).
"""

import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from process_sprite import finish_cell  # noqa: E402

K = 4                                   # vẽ ở 4x
W1, H1 = 128, 384
X0, X1 = 8, 120                        # mép tường ở 1x
LINE = "#442119"
C = {"cop": "#6E8087", "cop_hi": "#95B5BF", "cop_side": "#4F6B7A", "mer_face": "#5E6670",
     "walk": "#DCB17F", "walk_sh": "#B98A5E", "walk_hi": "#FFE2B0", "edge": "#2A1A12"}


def main():
    out = Path(sys.argv[1])
    W, H = W1 * K, H1 * K
    im = Image.new("RGBA", (W, H * 3), (0, 0, 0, 0))       # vẽ 3 ô dọc, lấy ô giữa -> liền mép
    d = ImageDraw.Draw(im)
    x = lambda v: v * K
    HH = H * 3
    # mặt đi
    d.rectangle([x(40), 0, x(108), HH], fill=C["walk"])
    d.rectangle([x(40), 0, x(45), HH], fill=C["walk_sh"])              # bóng lan can đổ sang phải
    # vân chéo giống mặt đi tường ngang: nét "/" sáng và tối xen kẽ, 16 px / nét
    for rep in range(-1, 3 * H1 // 16 + 2):
        y = rep * 16
        d.line([x(48), x(y + 14), x(60), x(y + 2)], fill=C["walk_sh"], width=K + 1)
        d.line([x(74), x(y + 22), x(88), x(y + 8)], fill=C["walk_sh"], width=K + 1)
        if rep % 2 == 0:
            d.line([x(62), x(y + 13), x(68), x(y + 7)], fill=C["walk_hi"], width=K)
        d.line([x(92), x(y + 12), x(102), x(y + 2)], fill=C["walk_sh"], width=K + 1)
    # gờ trong (phải)
    d.rectangle([x(108), 0, x(114), HH], fill=C["cop"])
    d.rectangle([x(114), 0, x(X1), HH], fill=C["cop_side"])
    d.line([x(108), 0, x(108), HH], fill=LINE, width=K)
    # lan can ngoài (trái): gờ liền + răng cưa
    d.rectangle([x(X0), 0, x(40), HH], fill=C["cop_side"])
    d.rectangle([x(X0), 0, x(26), HH], fill=C["cop"])
    d.line([x(40), 0, x(40), HH], fill=LINE, width=K)
    for k in range(3 * H1 // 32):
        y0 = k * 32
        # mặt trên răng (sáng) rộng hơn lan can một chút, mặt Nam (tối) bên dưới
        d.rectangle([x(X0), x(y0), x(44), x(y0 + 14)], fill=C["cop"], outline=LINE, width=K)
        d.line([x(X0 + 3), x(y0 + 3), x(X0 + 3), x(y0 + 11)], fill=C["cop_hi"], width=K)
        d.line([x(X0 + 3), x(y0 + 3), x(40), x(y0 + 3)], fill=C["cop_hi"], width=K)
        d.rectangle([x(X0), x(y0 + 14), x(44), x(y0 + 21)], fill=C["mer_face"], outline=LINE, width=K)
    # mép ngoài 2 bên
    d.line([x(X0), 0, x(X0), HH], fill=LINE, width=2 * K)
    d.line([x(X1), 0, x(X1), HH], fill=LINE, width=2 * K)

    tile = np.asarray(im)[H:2 * H]
    # @2x: thu từ 4x; viền ngoài thêm ở 2 mép dọc (tô thẳng, không dùng EDT để không chạm mép trên / dưới)
    big = np.asarray(Image.fromarray(np.tile(tile, (3, 1, 1))).resize((W1 * 2, H1 * 6), Image.LANCZOS))
    c2 = big[H1 * 2:H1 * 4].copy()
    edge = np.array([0x2A, 0x1A, 0x12, 255], np.uint8)
    c2[:, 2 * X0 - 4:2 * X0] = edge
    c2[:, 2 * X1:2 * X1 + 4] = edge
    c2, c1 = finish_cell(c2, (W1, H1))
    Image.fromarray(c2, "RGBA").save(out / "prop_wall_town_v@2x.png")
    Image.fromarray(c1, "RGBA").save(out / "prop_wall_town_v.png")
    seam = np.abs(c1[0].astype(int) - c1[-1].astype(int)).mean()
    inner = np.abs(np.diff(c1.astype(int), axis=0)).mean()
    print(f"prop_wall_town_v: {c1.shape[1]}x{c1.shape[0]}, đường nối dọc {seam / inner:.2f}")


if __name__ == "__main__":
    main()
