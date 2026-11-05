"""
art/tools/make_gate_side.py — cổng thành Đông/Tây `prop_gate_side` (ô 256×384), vẽ bằng thuật toán, ĐÚNG phối cảnh.

  uv run --python 3.12 --with pillow --with numpy --with scipy python art/tools/make_gate_side.py <out_dir>

Tường chạy Bắc–Nam, đường Đông–Tây chui qua lòng cổng. Camera nhìn về Bắc, cúi ~35°:
  - đế cổng = khối đất nện rộng hơn dải tường, thấy mặt trên (mặt đi) và mặt Nam (ĐẶC, không có vòm);
  - lối đi Đông–Tây: 2 miệng vòm tối ở mép Tây và mép Đông của đế (đường đất chui vào);
  - lầu cổng: mái ngói nóc chạy DỌC (Bắc–Nam), thấy 2 mái nghiêng + đầu hồi phía Nam, cột đỏ dưới hiên Nam;
  - lan can răng cưa ở mép ngoài (Tây) như prop_wall_town_v, gờ thấp mép trong.
Vẽ là cổng TÂY (răng cưa bên trái, giống tường dọc). Cổng ĐÔNG: lật ngang trong game, như tường dọc.
Chân = giữa đáy, cách đáy 8 px = mép Nam khoảng hở tường (gốc deco `gate_side` của server).
Tâm ngang x = 128 thẳng tâm dải tường dọc (x = 64 trong ô 128).
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from process_sprite import add_outer_outline, finish_cell, resize_premult  # noqa: E402

K = 4
W1, H1 = 256, 384
LINE = "#442119"
C = {"walk": "#DCB17F", "walk_sh": "#B98A5E", "walk_hi": "#FFE2B0", "face_dk": "#CDA374",
     "cop": "#6E8087", "cop_hi": "#95B5BF", "cop_side": "#4F6B7A", "mer_face": "#5E6670",
     "roof_lit": "#6E8087", "roof": "#4F6B7A", "roof_dk": "#3E5562", "roof_hi": "#95B5BF",
     "red": "#B8322A", "red_dk": "#8E3B32", "dark": "#2A1A12", "wood": "#6B3A22"}


def s(v):
    return v * K


def P(pts):
    return [(s(x), s(y)) for x, y in pts]


def main():
    out = Path(sys.argv[1])
    im = Image.new("RGBA", (s(W1), s(H1)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = K                                  # nét 1 px ở 1x

    # ---- đế cổng: mặt trên (mặt đi) y 120..318, mặt Nam y 318..375, x 52..204
    BX0, BX1, BT, BF, BB = 38, 218, 120, 318, 375
    d.rectangle(P([(BX0, BF), (BX1, BB)]), fill=C["walk"], outline=LINE, width=lw)          # mặt Nam
    for yy in (330, 343, 356):                                                               # vân nện
        d.line(P([(BX0 + 6, yy), (BX1 - 6, yy)]), fill=C["walk_sh"], width=lw)
    d.rectangle(P([(BX0 + 1, 364), (BX1 - 1, BB - 1)]), fill=C["face_dk"])                  # chân tối
    d.line(P([(BX0 + 3, BF + 3), (BX0 + 3, BB - 3)]), fill=C["walk_hi"], width=lw)          # mép sáng trái
    d.rectangle(P([(BX0, BT), (BX1, BF)]), fill=C["walk"], outline=LINE, width=lw)          # mặt trên
    for k in range(-1, 14):                                                                 # vân chéo mặt đi
        y = BT + 6 + k * 16
        d.line(P([(76, y + 10), (84, y + 2)]), fill=C["walk_sh"], width=lw + 1)
        d.line(P([(186, y + 14), (196, y + 4)]), fill=C["walk_sh"], width=lw + 1)

    # ---- lan can răng cưa mép ngoài (Tây) + gờ thấp mép trong (Đông), như tường dọc
    d.rectangle(P([(BX0, BT), (BX0 + 22, BF)]), fill=C["cop_side"], outline=LINE, width=lw)
    for y0 in range(BT, BF - 12, 32):
        if 186 < y0 + 10 < 306:          # chừa chỗ miệng vòm (lan can vẫn liền phía trên)
            pass
        d.rectangle(P([(BX0 - 2, y0), (BX0 + 26, y0 + 13)]), fill=C["cop"], outline=LINE, width=lw)
        d.line(P([(BX0 + 1, y0 + 3), (BX0 + 22, y0 + 3)]), fill=C["cop_hi"], width=lw)
        d.rectangle(P([(BX0 - 2, y0 + 13), (BX0 + 26, y0 + 19)]), fill=C["mer_face"], outline=LINE, width=lw)
    d.rectangle(P([(BX1 - 8, BT), (BX1, BF)]), fill=C["cop_side"], outline=LINE, width=lw)
    d.line(P([(BX1 - 8, BT), (BX1 - 8, BF)]), fill=C["cop"], width=2 * lw)

    for x0 in range(BX0 + 30, BX1 - 14, 22):                                               # răng cưa mép Nam
        d.rectangle(P([(x0, BF - 10), (x0 + 12, BF)]), fill=C["cop"], outline=LINE, width=lw)
        d.line(P([(x0 + 2, BF - 8), (x0 + 10, BF - 8)]), fill=C["cop_hi"], width=lw)
    # ---- miệng vòm lối đi Đông–Tây (2 mép, vẽ đè lan can) — đường chui qua dưới cổng
    for side in (-1, 1):
        ex = BX0 if side < 0 else BX1
        top, bot, dep = 150, 314, 30
        rim = [(ex + side * 3, bot), (ex + side * 3, top + 26), (ex - side * 4, top + 8), (ex - side * 15, top - 2),
               (ex - side * (dep + 3), top + 8), (ex - side * (dep + 6), top + 26), (ex - side * (dep + 6), bot)]
        d.polygon(P(rim), fill=C["face_dk"], outline=LINE)
        hole = [(ex, bot), (ex, top + 28), (ex - side * 6, top + 14), (ex - side * 15, top + 8),
                (ex - side * dep, top + 14), (ex - side * dep, top + 28), (ex - side * dep, bot)]
        d.polygon(P(hole), fill=C["dark"])
        d.line(P(hole[1:-1]), fill=LINE, width=lw)
        for k in range(3):                                   # nền đường đất tối dần vào trong lòng cổng
            d.line(P([(ex - side * (2 + k * 9), bot - 3), (ex - side * (8 + k * 9), bot - 3)]),
                   fill=C["wood"], width=2 * lw)
        for yy in range(top + 34, bot - 6, 14):              # đá xây vành vòm
            d.line(P([(ex + side * 3, yy), (ex, yy)]), fill=C["walk_sh"], width=lw)

    # ---- lầu cổng: cột + xà dưới hiên Nam (thấy mặt Nam ngắn của lầu)
    LX0, LX1 = 92, 164
    d.rectangle(P([(LX0, 262), (LX1, 300)]), fill=C["dark"])
    for px in (LX0 + 10, LX1 - 26):
        d.rectangle(P([(px, 272), (px + 16, 292)]), fill=C["red_dk"], outline=LINE, width=lw)   # cửa sổ song
    d.rectangle(P([(LX0 - 2, 296), (LX1 + 2, 304)]), fill=C["wood"], outline=LINE, width=lw)  # bậc nền gỗ
    for px in (LX0, LX0 + 26, LX1 - 32, LX1 - 6):
        d.rectangle(P([(px, 262), (px + 6, 298)]), fill=C["red"], outline=LINE, width=lw)
        d.line(P([(px + 1, 264), (px + 1, 296)]), fill="#D9433A", width=lw)
    d.rectangle(P([(LX0 - 4, 262), (LX1 + 4, 270)]), fill=C["red_dk"], outline=LINE, width=lw)  # xà

    # ---- mái ngói nóc chạy dọc: 2 mái nghiêng (trái sáng, phải tối) + đầu hồi Nam
    RX0, RX1, RT, RB = 72, 184, 92, 266           # mép hiên
    ridge_t, ridge_b = 104, 222                   # nóc
    left = [(RX0, RT + 10), (128, ridge_t), (128, ridge_b), (RX0 + 4, RB)]
    right = [(128, ridge_t), (RX1, RT + 10), (RX1 - 4, RB), (128, ridge_b)]
    hip = [(RX0 + 4, RB), (128, ridge_b), (RX1 - 4, RB)]
    d.polygon(P(left), fill=C["roof_lit"])
    d.polygon(P(right), fill=C["roof"])
    for k in range(10):                                                 # rãnh ngói: ngang, từ nóc xuống hiên
        y = ridge_t + 6 + k * 13
        if y > ridge_b - 4:
            break
        d.line(P([(RX0 + 4, y + 8), (126, y)]), fill=C["roof"], width=2 * lw)
        d.line(P([(130, y), (RX1 - 4, y + 8)]), fill=C["roof_dk"], width=2 * lw)
        d.line(P([(RX0 + 4, y + 10), (126, y + 2)]), fill=C["roof_hi"], width=lw)
    d.polygon(P(hip), fill=C["roof"])
    for k in range(1, 6):                                               # rãnh ngói đầu hồi: đứng
        x = RX0 + 4 + k * (RX1 - RX0 - 8) / 6
        ytop = ridge_b + abs(x - 128) / (128 - RX0 - 4) * (RB - ridge_b)
        d.line(P([(x, ytop + 2), (x, RB - 2)]), fill=C["roof_dk"], width=lw)
    for poly in (left, right, hip):
        d.line(P(poly + [poly[0]]), fill=LINE, width=lw, joint="curve")
    # nóc + 2 đầu nóc cong
    d.line(P([(128, ridge_t - 4), (128, ridge_b)]), fill=C["roof_dk"], width=5 * K)
    d.line(P([(128, ridge_t - 4), (128, ridge_b)]), fill=LINE, width=lw)
    d.line(P([(126, ridge_t - 2), (126, ridge_b - 4)]), fill=C["roof_hi"], width=lw)
    for (cx, cy, dx) in ((RX0, RT + 10, -1), (RX1, RT + 10, 1), (RX0 + 4, RB, -1), (RX1 - 4, RB, 1)):
        d.line(P([(cx, cy), (cx + dx * 7, cy - 7), (cx + dx * 5, cy - 11)]), fill=LINE, width=2 * lw)
    d.ellipse(P([(124, ridge_t - 10), (132, ridge_t - 2)]), fill=C["roof_dk"], outline=LINE, width=lw)
    d.ellipse(P([(124, ridge_b - 2), (132, ridge_b + 6)]), fill=C["roof_dk"], outline=LINE, width=lw)
    # mép hiên sáng (ánh sáng trên-trái)
    d.line(P([(RX0 + 1, RT + 12), (RX0 + 5, RB - 2)]), fill=C["roof_hi"], width=lw)

    # ---- xuất: 4x -> @2x (viền ngoài 2 px) -> 1x, ép màu bảng §6
    big = np.asarray(im)
    c2 = resize_premult(big, (2 * W1, 2 * H1))
    c2 = add_outer_outline(c2, 2)
    c2, c1 = finish_cell(c2, (W1, H1))
    Image.fromarray(c2, "RGBA").save(out / "prop_gate_side@2x.png")
    Image.fromarray(c1, "RGBA").save(out / "prop_gate_side.png")
    ys = np.nonzero(c1[..., 3].max(1) > 0)[0]
    xs = np.nonzero(c1[..., 3].max(0) > 0)[0]
    print(f"prop_gate_side: nội dung {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1}, đáy y={ys.max()}")


if __name__ == "__main__":
    main()
