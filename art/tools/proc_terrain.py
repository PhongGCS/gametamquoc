"""
art/tools/proc_terrain.py — texture nền vẽ bằng thuật toán, liền mép tuyệt đối (mọi hình vẽ quấn vòng theo ô 512).
Dùng cho nền có cấu trúc đều mà cách trộn ảnh AI không làm liền được (đá lát), và để rải hạt lên nền phẳng.

  python art/tools/proc_terrain.py town <out.png>          # sân lát đá trong thành
  python art/tools/proc_terrain.py speckle <in.png> <out.png> [seed]   # rải hạt sỏi lên texture có sẵn

Màu: chỉ dùng mã trong STYLE_GUIDE §6 và tông bóng / sáng suy ra (§5).
"""

import colorsys
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

N = 512
SS = 2  # vẽ ở 2x rồi thu nhỏ cho mép mềm


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(rgb, amt=0.75, hue=-15):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb((h + hue / 360) % 1, l * amt, s))


def light(rgb, amt=0.35):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, min(1, l + (1 - l) * amt), s))


def wrap_draw(draw_fn, size):
    """Gọi draw_fn(dx, dy) cho 9 bản dời để hình vắt qua mép xuất hiện ở mép đối diện."""
    for dx in (-size, 0, size):
        for dy in (-size, 0, size):
            draw_fn(dx, dy)


def town(out):
    rnd = random.Random(184)
    S = N * SS
    stone = hexrgb("#B7AFA0")
    joint = shade(stone, 0.72)
    hi = light(stone, 0.25)
    sh = shade(stone, 0.9, 0)
    grass = hexrgb("#6AA04B")
    im = Image.new("RGB", (S, S), joint)
    d = ImageDraw.Draw(im)
    rows = 8                                  # 8 hàng đá / ô 512 -> mỗi hàng 64 px
    rh = S // rows
    gap = 3 * SS
    for r in range(rows):
        y0 = r * rh
        x = (rnd.randint(0, 3) * 16 * SS) if r % 2 else 0
        widths = []
        total = 0
        while total < S:                      # chia hàng thành các viên dài 60–110 px, tổng đúng bằng S
            w = rnd.choice([60, 70, 80, 90, 100, 110]) * SS
            if S - total - w < 50 * SS:
                w = S - total
            widths.append(w)
            total += w
        for w in widths:
            col = rnd.choice([stone, stone, stone, sh, hi])
            x0, x1, y1 = x + gap, x + w - gap, y0 + rh - gap

            def box(dx, dy, x0=x0, x1=x1, y0=y0 + gap, y1=y1, col=col):
                d.rounded_rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], radius=6 * SS, fill=col)
                # bóng nhỏ dưới-phải trong viên (cel 2 tông)
                d.rectangle([x0 + dx + 4 * SS, y1 + dy - 5 * SS, x1 + dx - 3 * SS, y1 + dy - 2 * SS],
                            fill=shade(col, 0.9))
            wrap_draw(box, S)
            x = (x + w) % S
    # búi cỏ nhỏ trong khe
    for _ in range(26):
        cx, cy = rnd.randrange(S), rnd.randrange(rows) * rh

        def tuft(dx, dy, cx=cx, cy=cy):
            for k in range(3):
                d.line([cx + dx + (k - 1) * 4 * SS, cy + dy, cx + dx + (k - 1) * 7 * SS, cy + dy - 7 * SS],
                       fill=grass, width=2 * SS)
        wrap_draw(tuft, S)
    im.resize((N, N), Image.LANCZOS).save(out)


def grass(out, seed=33):
    """Đồng cỏ: nền #7DB35A, mảng sáng #8FC266 nhỏ mờ, búi cỏ #6AA04B, chấm hoa thưa (giống cỏ ở mẩu nền chuẩn)."""
    rnd = random.Random(seed)
    S = N * SS
    base, lite, dark = hexrgb("#7DB35A"), hexrgb("#8FC266"), hexrgb("#6AA04B")
    flowers = [hexrgb("#E8C547"), hexrgb("#EFE8D8"), hexrgb("#F4A6B8")]
    im = Image.new("RGB", (S, S), base)
    d = ImageDraw.Draw(im)
    for i in range(18):                              # mảng màu mềm, kích thước vừa, không mảng nào nổi bật
        cx, cy = rnd.randrange(S), rnd.randrange(S)
        col = lite if i % 2 else dark
        blobs = [(cx + rnd.randint(-40, 40) * SS, cy + rnd.randint(-20, 20) * SS, rnd.randint(18, 34) * SS)
                 for _ in range(4)]

        def patch(dx, dy, blobs=blobs, col=col):
            for bx, by, r in blobs:
                d.ellipse([bx + dx - r, by + dy - r * 0.6, bx + dx + r, by + dy + r * 0.6], fill=col)
        wrap_draw(patch, S)
    im = Image.blend(Image.new("RGB", (S, S), base), im, 0.55)   # giảm tương phản mảng
    d = ImageDraw.Draw(im)
    for _ in range(70):                              # búi cỏ 3 nét
        cx, cy = rnd.randrange(S), rnd.randrange(S)

        def tuft(dx, dy, cx=cx, cy=cy):
            for k in (-1, 0, 1):
                d.line([cx + dx + k * 3 * SS, cy + dy, cx + dx + k * 6 * SS, cy + dy - (8 - abs(k) * 2) * SS],
                       fill=dark, width=2 * SS)
        wrap_draw(tuft, S)
    for _ in range(22):                              # hoa dại nhỏ, thưa
        cx, cy, col = rnd.randrange(S), rnd.randrange(S), rnd.choice(flowers)

        def fl(dx, dy, cx=cx, cy=cy, col=col):
            d.ellipse([cx + dx - 3 * SS, cy + dy - 3 * SS, cx + dx + 3 * SS, cy + dy + 3 * SS], fill=col)
        wrap_draw(fl, S)
    im.resize((N, N), Image.LANCZOS).save(out)


def speckle(src, out, seed=7):
    rnd = random.Random(seed)
    im = Image.open(src).convert("RGB").resize((N * SS, N * SS), Image.NEAREST)
    S = N * SS
    d = ImageDraw.Draw(im)
    base = np.asarray(im).reshape(-1, 3).mean(0)
    dark, lite = shade(tuple(int(c) for c in base), 0.8), light(tuple(int(c) for c in base), 0.25)
    for i in range(140):
        cx, cy = rnd.randrange(S), rnd.randrange(S)
        r = rnd.choice([2, 2, 3, 3, 4]) * SS
        col = dark if i % 3 else lite

        def dot(dx, dy, cx=cx, cy=cy, r=r, col=col):
            d.ellipse([cx + dx - r, cy + dy - r * 0.7, cx + dx + r, cy + dy + r * 0.7], fill=col)
        wrap_draw(dot, S)
    im.resize((N, N), Image.LANCZOS).save(out)


if __name__ == "__main__":
    if sys.argv[1] == "town":
        town(sys.argv[2])
    elif sys.argv[1] == "grass":
        grass(sys.argv[2])
    else:
        speckle(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 7)
