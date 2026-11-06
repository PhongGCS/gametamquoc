"""terrain_v7b.py — terrain vùng 7 (0 credit), hàm terrain_v2 (map_v2) + strokes (terrain_v5):
nhiễu tuần hoàn + hình quấn 9 bản dời, vẽ 1024 -> 512 -> ép bảng §6. Liền mép theo cách dựng.
  dingjun (sườn núi Định Quân Sơn: cỏ núi + đá lộ + đá vụn) · hanzhong (lát đá thành Hán Trung, đá xám đậm của Ngụy)
  tools/py tools/terrain_v7b.py sprites
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terrain_v2 import (S, fbm, finish, hexrgb, layer, light, palette_from_style_guide, seam_ratio,  # noqa: E402
                        shade, speckle, tones, tufts, wrap)
from terrain_v5 import strokes  # noqa: E402

H = hexrgb


def dingjun(rnd):
    """Sườn núi: cỏ núi #6AA04B / #5E8F45 / #708A40, mảng đá lộ #8C8579 (mặt sáng #A39F97, khe #6E6A62), đá vụn, cỏ núi."""
    img = tones("#6AA04B", [("#5E8F45", 0.8), ("#7DB35A", 1.25), ("#708A40", 1.55)], 701, 150)
    rock = fbm(703, 120)
    layer(img, rock > 0.75, H("#A89A7E"))        # đất đá lẫn sỏi viền quanh đá lộ
    layer(img, rock > 0.92, H("#6E6A62"))        # bóng/khe đá
    up = np.roll(rock, 6, 0)                     # dời lên 6 px -> mép dưới tối (khối nổi)
    layer(img, (rock > 0.98) & (up > 0.98), H("#8C8579"))  # thân đá lộ
    hi = fbm(704, 40)
    layer(img, (rock > 1.25) & (up > 1.25) & (hi > 0.0), H("#A39F97"))  # mặt sáng của đá
    layer(img, (rock > 1.7) & (up > 1.7) & (hi > 0.6), H("#B7AFA0"))
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    grass = rock < 0.7
    strokes(d, rnd, 650, [H("#5E8F45"), H("#316B2F")], 12, 3, ang=-math.pi / 2 + 0.3, mask=grass)
    strokes(d, rnd, 420, [H("#8FC266"), H("#7DB35A")], 10, 3, ang=-math.pi / 2 - 0.25, mask=grass)
    # vết nứt đá: vài nét gãy trên vùng đá
    rk = rock > 1.1
    k = 0
    while k < 60:
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if not rk[int(y), int(x)]: continue
        k += 1
        pts = [(x, y)]
        for _ in range(3):
            pts.append((pts[-1][0] + rnd.uniform(-14, 14), pts[-1][1] + rnd.uniform(6, 16)))
        wrap(d, lambda d, dx, dy, pts=pts: d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=H("#524D4A"), width=4))
    speckle(im, rnd, 70, [H("#9C8F85"), H("#8C8579"), H("#A39F97")], 4, 10)
    tufts(im, rnd, 40, [H("#8FC266"), H("#6AA04B"), H("#B9A27E")], 14)
    # hoa dại núi lấm tấm
    for _ in range(26):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if not grass[int(y), int(x)]: continue
        c = rnd.choice(["#EFE8D8", "#E8C547"])
        wrap(d, lambda d, dx, dy, x=x, y=y, c=c: (d.ellipse((x + dx - 5, y + dy - 4, x + dx + 5, y + dy + 4), fill=shade(H(c), .75)),
                                                   d.ellipse((x + dx - 4, y + dy - 4, x + dx + 3, y + dy + 2), fill=H(c))))
    return im


def hanzhong(rnd):
    """Lát đá thành Hán Trung (Ngụy): phiến đá vuông lớn xám đậm, xếp thẳng hàng (không so le như Từ Châu),
    mạch tối #524D4A, phiến #8C8579/#7F8287/#9C8F85/#6E6A62, phiến nứt, rêu khe, vài phiến mất lộ đất."""
    img = np.zeros((S, S, 3), np.uint8)
    img[:] = H("#524D4A")
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    dirt = fbm(711, 170)
    cols = [H(c) for c in ("#8C8579", "#8C8579", "#8C8579", "#9C8F85", "#6E6A62", "#6E6A62")]
    bw = bh = 128
    for r in range(S // bh):
        off = (r % 2) * (bw // 2) if r % 4 >= 2 else 0       # 2 hàng thẳng, 2 hàng lệch nửa phiến
        for c in range(S // bw):
            x, y = c * bw + off, r * bh
            cx, cy = int(x + bw / 2) % S, int(y + bh / 2) % S
            col = None if (dirt[cy, cx] > 2.0 or rnd.random() < 0.008) else rnd.choice(cols)

            def f(d, dx, dy, x=x, y=y, col=col):
                if col is None:
                    d.rectangle((x + dx + 2, y + dy + 2, x + dx + bw - 2, y + dy + bh - 2), fill=H("#846B59"))
                    d.ellipse((x + dx + 30, y + dy + 40, x + dx + 62, y + dy + 62), fill=H("#6E6A62"))
                    d.ellipse((x + dx + 70, y + dy + 70, x + dx + 92, y + dy + 86), fill=H("#9C8F85"))
                    return
                d.rounded_rectangle((x + dx + 4, y + dy + 4, x + dx + bw - 4, y + dy + bh - 4), 10, fill=shade(col, 0.8))
                d.rounded_rectangle((x + dx + 4, y + dy + 4, x + dx + bw - 6, y + dy + bh - 10), 10, fill=col)
                d.line((x + dx + 14, y + dy + 10, x + dx + bw * 0.6, y + dy + 10), fill=light(col, 0.25), width=3)
                d.line((x + dx + 10, y + dy + 14, x + dx + 10, y + dy + bh * 0.5), fill=light(col, 0.18), width=3)
            wrap(d, f)
            if col is not None and rnd.random() < 0.14:      # phiến nứt
                pts = [(x + rnd.uniform(20, 60), y + rnd.uniform(14, 30))]
                for _ in range(4):
                    pts.append((pts[-1][0] + rnd.uniform(8, 22), pts[-1][1] + rnd.uniform(-6, 18)))
                wrap(d, lambda d, dx, dy, pts=pts: d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=H("#524D4A"), width=4))
            if col is not None and rnd.random() < 0.25:      # ố mòn (vệt sáng/tối loang)
                ex, ey, er = x + rnd.uniform(30, 90), y + rnd.uniform(30, 90), rnd.uniform(10, 22)
                cc = shade(col, 0.9)
                wrap(d, lambda d, dx, dy, ex=ex, ey=ey, er=er, cc=cc: d.ellipse((ex + dx - er, ey + dy - er * .7, ex + dx + er, ey + dy + er * .7), fill=cc))
    # rêu mọc dọc mạch (đốm nhỏ xanh tối tại các giao điểm mạch)
    for _ in range(40):
        gx = rnd.randrange(S // 64) * 64; gy = rnd.randrange(S // bh) * bh
        x, y = gx + rnd.uniform(-6, 6), gy + rnd.uniform(-6, 6)
        wrap(d, lambda d, dx, dy, x=x, y=y: (d.ellipse((x + dx - 9, y + dy - 6, x + dx + 9, y + dy + 6), fill=H("#546B34")),
                                              d.ellipse((x + dx - 6, y + dy - 5, x + dx + 4, y + dy + 2), fill=H("#708A40"))))
    tufts(im, rnd, 16, [H("#708A40"), H("#5E8F45")], 10)
    speckle(im, rnd, 14, [H("#9C8F85"), H("#6E6A62")], 3, 6)
    return im


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([dingjun, hanzhong]):
        a = finish(fn(random.Random(707 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        sx, sy = seam_ratio(a)
        print(f"terrain_{fn.__name__}: nối ngang {sx:.2f} dọc {sy:.2f}")


if __name__ == "__main__":
    main()
