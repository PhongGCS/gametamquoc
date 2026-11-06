"""terrain_v4b.py <out_dir> — 2 texture nền vùng 4 (0 credit), liền mép tuyệt đối (nhiễu tuần hoàn FFT + hình vẽ quấn 9 bản dời).
hapi_flood: đồng ngập Hạ Bi — nước đục nông + gò bùn + gốc lúa ngập + gợn sóng.
shouchun_palace: sàn gạch vàng cung Viên Thuật — viên 64 px, vát sáng/tối, hoa văn mây-chữ thập ở viên xen kẽ, mạch đồng thau."""
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tlib import N, S, fbm, layer, wrap, tufts, speckle, finish, tones, palette_from_style_guide  # noqa
from proc_terrain import hexrgb, light, shade  # noqa


def hapi_flood(rnd):
    img = tones("#6E8087", [("#4F6B7A", 1.15), ("#85A1B0", 1.0)], 61, 140)
    m = fbm(63, 110)
    layer(img, m > 0.82, hexrgb("#6B4A22"))      # bùn ướt ven gò
    layer(img, m > 0.98, hexrgb("#7A5230"))      # gò bùn
    layer(img, (m > 0.98) & (fbm(64, 60) > 0.9), hexrgb("#8A5A34"))
    layer(img, m > 1.75, hexrgb("#5F7838"))      # cỏ úng trên gò cao
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    water = m <= 0.78
    rip = hexrgb("#95B5BF")
    cnt = 0
    while cnt < 46:                              # gợn sóng
        x, y = rnd.randrange(S), rnd.randrange(S)
        if not water[y, x]:
            continue
        cnt += 1
        L = rnd.uniform(10, 22)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.arc((x + dx - L, y + dy - 5, x + dx + L, y + dy + 5), 200, 340, fill=rip, width=3))
    # gốc lúa ngập: chùm nhô khỏi nước theo hàng lệch
    rows = fbm(65, 120)
    cnt = 0
    while cnt < 60:
        x, y = rnd.randrange(S), rnd.randrange(S)
        if not water[y, x] or rows[y, x] < -0.2:
            continue
        cnt += 1
        c = rnd.choice([hexrgb("#B9A27E"), hexrgb("#5E8F45"), hexrgb("#829F3F")])
        sh = shade(c, 0.7)
        bl = [(rnd.uniform(-0.5, 0.5), rnd.uniform(0.7, 1.0)) for _ in range(rnd.randint(3, 5))]
        hh = rnd.uniform(10, 16)

        def f(d, dx, dy, x=x, y=y, c=c, sh=sh, bl=bl, hh=hh):
            d.arc((x + dx - 9, y + dy - 3, x + dx + 9, y + dy + 4), 0, 180, fill=rip, width=2)
            for a, l in bl:
                d.line((x + dx, y + dy, x + dx + a * hh, y + dy - l * hh), fill=sh, width=5)
            for a, l in bl:
                d.line((x + dx, y + dy, x + dx + a * hh * 0.95, y + dy - l * hh * 0.95), fill=c, width=3)
        wrap(d, f)
    # cỏ trên gò
    cnt = 0
    while cnt < 14:
        x, y = rnd.randrange(S), rnd.randrange(S)
        if m[y, x] < 1.3:
            continue
        cnt += 1
        tufts_one(d, rnd, x, y, [hexrgb("#6AA04B"), hexrgb("#5E8F45")], 13)
    return im


def tufts_one(d, rnd, x, y, cols, h):
    c = rnd.choice(cols)
    sh = shade(c, 0.7)
    bl = [(rnd.uniform(-0.6, 0.6), rnd.uniform(0.7, 1.0)) for _ in range(rnd.randint(3, 5))]

    def f(d, dx, dy):
        for a, l in bl:
            d.line((x + dx, y + dy, x + dx + a * h, y + dy - l * h), fill=sh, width=5)
        for a, l in bl:
            d.line((x + dx, y + dy, x + dx + a * h * .95, y + dy - l * h * .95), fill=c, width=3)
    wrap(d, f)


def shouchun_palace(rnd):
    joint = hexrgb("#A87B2E")
    im = Image.new("RGB", (S, S), joint)
    d = ImageDraw.Draw(im)
    n = 8
    c = S // n
    g = 3
    cols = [hexrgb("#D4A537")] * 7 + [hexrgb("#C9962A"), hexrgb("#E0B23A")]
    carve = hexrgb("#C9962A")
    for r in range(n):
        for q in range(n):
            x0, y0, x1, y1 = q * c + g, r * c + g, (q + 1) * c - g, (r + 1) * c - g
            col = rnd.choice(cols)
            d.rectangle([x0, y0, x1, y1], fill=col)
            d.rectangle([x0, y1 - 8, x1, y1], fill=hexrgb("#C9962A"))          # vát dưới
            d.rectangle([x0, y0, x1, y0 + 5], fill=hexrgb("#E1BD6F"))           # vát trên
            if r % 2 == 0 and q % 2 == 0:                                              # hoa văn: hình thoi + 4 cánh mây
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 2
                k = 22
                d.polygon([(cx, cy - k), (cx + k, cy), (cx, cy + k), (cx - k, cy)], outline=carve, width=3)
                for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    d.arc((cx + sx * 34 - 9, cy + sy * 34 - 9, cx + sx * 34 + 9, cy + sy * 34 + 9), 0, 360, fill=carve, width=3)
                d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=light(col, 0.3), outline=carve, width=2)
            if rnd.random() < 0.12:                                             # vết xước nhỏ
                x = rnd.uniform(x0 + 10, x1 - 30)
                y = rnd.uniform(y0 + 10, y1 - 20)
                d.line((x, y, x + rnd.uniform(14, 26), y + rnd.uniform(-4, 6)), fill=shade(col, 0.8), width=2)
    # ánh bóng (phản chiếu) loang: vệt sáng mềm theo nhiễu tuần hoàn
    a = np.asarray(im).copy()
    sh = fbm(71, 160)
    hi = (sh > 99)
    a[hi] = np.clip(a[hi].astype(int) + 18, 0, 255)
    return Image.fromarray(a)


def seam_ratio(a):
    a = a.astype(float)
    return (np.abs(a[:, 0] - a[:, -1]).mean() / np.abs(np.diff(a, axis=1)).mean(),
            np.abs(a[0] - a[-1]).mean() / np.abs(np.diff(a, axis=0)).mean())


if __name__ == "__main__":
    out = Path(sys.argv[1])
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([hapi_flood, shouchun_palace]):
        a = finish(fn(random.Random(404 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        print(f"terrain_{fn.__name__}: nối ngang %.2f dọc %.2f" % seam_ratio(a))
