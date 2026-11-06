"""terrain_v4.py — 3 terrain vùng 4 (0 credit), dùng hàm của terrain_v2 (map_v2): nhiễu tuần hoàn + hình quấn 9 bản dời,
vẽ 1024 -> trung bình khối 2×2 -> 512 -> ép bảng §6. Liền mép tuyệt đối theo cách dựng.
  tools/py tools/terrain_v4.py sprites
"""
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terrain_v2 import (S, fbm, finish, hexrgb, layer, light, palette_from_style_guide, seam_ratio, shade,  # noqa: E402
                        speckle, tones, tufts, wrap)


def xuzhou(rnd):
    """Thành Từ Châu: đường lát đá xám (viên 64×32 ở 1x, xây so le), vài chỗ mất đá lộ đất + cỏ khe."""
    img = np.zeros((S, S, 3), np.uint8)
    img[:] = hexrgb("#8C8579")  # mạch
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    dirt = fbm(61, 170)
    cols = [hexrgb(c) for c in ("#B7AFA0", "#B7AFA0", "#B4B0A8", "#C6BDAB", "#A39F97")]
    bw, bh = 128, 64
    for r in range(S // bh):
        off = (r % 2) * (bw // 2)
        for c in range(S // bw):
            x, y = c * bw + off, r * bh
            cx, cy = int(x + bw / 2) % S, int(y + bh / 2) % S
            if dirt[cy, cx] > 1.6 or rnd.random() < 0.012:
                col = None
            else:
                col = rnd.choice(cols)
            def f(d, dx, dy, x=x, y=y, col=col):
                if col is None:
                    d.rectangle((x + dx, y + dy, x + dx + bw, y + dy + bh), fill=hexrgb("#A89A7E"))
                    d.ellipse((x + dx + 30, y + dy + 20, x + dx + 60, y + dy + 40), fill=hexrgb("#9C8F85"))
                    return
                d.rounded_rectangle((x + dx + 3, y + dy + 3, x + dx + bw - 3, y + dy + bh - 3), 8, fill=shade(col, 0.85))
                d.rounded_rectangle((x + dx + 3, y + dy + 3, x + dx + bw - 4, y + dy + bh - 8), 8, fill=col)
                d.line((x + dx + 12, y + dy + 8, x + dx + bw * 0.55, y + dy + 8), fill=light(col, 0.3), width=3)
            wrap(d, f)
            if col is not None and rnd.random() < 0.08:  # viên nứt
                pts = [(x + rnd.uniform(20, 50), y + rnd.uniform(10, 20))]
                for _ in range(3):
                    pts.append((pts[-1][0] + rnd.uniform(10, 25), pts[-1][1] + rnd.uniform(-8, 14)))
                wrap(d, lambda d, dx, dy, pts=pts: d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=hexrgb("#8C8579"), width=3))
    # bụi đất loang mỏng quanh chỗ mất đá
    tufts(im, rnd, 22, [hexrgb("#6AA04B"), hexrgb("#7DB35A")], 12)
    return im


def huai_bank(rnd):
    """Bến sông Hoài: bãi bùn xám nâu ven sông, mảng cát khô, vũng nước đọng có ánh, gợn cát, sỏi, cỏ thưa."""
    img = tones("#927D6F", [("#846B59", 0.85), ("#A89A7E", 1.05), ("#AF9886", 1.35)], 71, 140)
    w = fbm(73, 120)
    layer(img, w > 1.3, hexrgb("#6E6A62"))
    layer(img, w > 1.4, hexrgb("#5E6670"))
    layer(img, w > 1.5, hexrgb("#4F6B7A"))
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    wm = w > 1.75
    cnt = 0
    while cnt < 22:
        x, y = rnd.randrange(S), rnd.randrange(S)
        if not wm[y, x]:
            continue
        cnt += 1
        L = rnd.uniform(10, 18)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.arc((x + dx - L, y + dy - 4, x + dx + L, y + dy + 4), 200, 340, fill=hexrgb("#8FD0E6"), width=3))
    # gợn cát (vệt cong ngắn) trên bùn khô
    dry = w < 0.6
    cnt = 0
    while cnt < 60:
        x, y = rnd.randrange(S), rnd.randrange(S)
        if not dry[y, x]:
            continue
        cnt += 1
        L = rnd.uniform(18, 34)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.arc((x + dx - L, y + dy - 6, x + dx + L, y + dy + 6), 200, 340, fill=hexrgb("#846B59"), width=3))
    speckle(im, rnd, 30, [hexrgb("#A39F97"), hexrgb("#8C8579"), hexrgb("#C6BDAB")], 4, 8)
    tufts(im, rnd, 26, [hexrgb("#6AA04B"), hexrgb("#B9A27E")], 14)
    return im


def mangdang(rnd):
    """Núi Mang Đãng: nền đá núi #8C8579, mảng đá sáng/tối + đất sỏi, vết nứt, đá vụn, cỏ khô."""
    img = tones("#8C8579", [("#9C8F85", 0.9), ("#6E6A62", 1.25), ("#A89A7E", 1.2)], 81, 150)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    crack = hexrgb("#524D4A")
    for _ in range(18):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        pts = [(x, y)]
        for _ in range(rnd.randint(3, 6)):
            x += rnd.uniform(-26, 26)
            y += rnd.uniform(-18, 18)
            pts.append((x, y))
        wrap(d, lambda d, dx, dy, pts=pts: d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=crack, width=3))
        if rnd.random() < 0.5:
            wrap(d, lambda d, dx, dy, pts=pts: d.line([(p[0] + dx + 2, p[1] + dy + 3) for p in pts], fill=hexrgb("#A39F97"), width=2))
    speckle(im, rnd, 40, [hexrgb("#9C8F85"), hexrgb("#6E6A62"), hexrgb("#A39F97")], 5, 11)
    speckle(im, rnd, 30, [hexrgb("#8C8579"), hexrgb("#7F8287")], 3, 5)
    tufts(im, rnd, 34, [hexrgb("#B9A27E"), hexrgb("#C8A866"), hexrgb("#708A40")], 14)
    return im


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([xuzhou, huai_bank, mangdang]):
        a = finish(fn(random.Random(404 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        sx, sy = seam_ratio(a)
        print(f"terrain_{fn.__name__}: nối ngang {sx:.2f} dọc {sy:.2f}")


if __name__ == "__main__":
    main()
