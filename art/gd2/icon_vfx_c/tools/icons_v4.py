"""
art/gd2/icon_vfx_b/tools/icons_v4.py — icon vùng 4 (64×64, không khung độ hiếm), vẽ bằng script, 0 credit.

  cd server-hero-tam-quoc && uv run --python 3.12 --with pillow --with numpy --with scipy \
      python art/gd2/icon_vfx_b/tools/icons_v4.py

Pipeline như art/gd2/icon_vfx/tools/make_icons_gd2.py: vẽ polygon @8x trên lưới 128 → place 112/128 → viền ngoài 2 px
#2A1A12 → sắc mép → ép màu §6 → 64.
- rang_ca_sau: 1 răng nanh to cong (ngà) + 2 răng nhỏ xâu trên dây da (đọc ra "răng" ngay, không nhầm quả/lá).
- vo_ruou: vò đất nung vai rộng, nút vải đỏ buộc dây, nhãn giấy đỏ chữ 酒 (font OFL MaShanZheng).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
NV = HERE.parent
ART = NV.parents[1]
sys.path.insert(0, str(ART / "icons"))
sys.path.insert(0, str(ART / "tools"))
import make_icons as MI  # noqa: E402
from process_sprite import add_outer_outline  # noqa: E402

OUT = NV / "sprites"
FONT_CJK = str(ART / "ui" / "fonts" / "mashanzheng" / "MaShanZheng-Regular.ttf")
S = 8


def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


OL = hx("2A1A12")
IVORY, IVORY_D, IVORY_L, BONE = hx("EFE8D8"), hx("D8D2C4"), hx("FFFFFF"), hx("B9A27E")
LEATHER, LEATHER_D = hx("8A5A34"), hx("6B3A22")


def P(pts):
    return [(x * S, y * S) for x, y in pts]


def canvas():
    im = Image.new("RGBA", (128 * S, 128 * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def crop(im):
    sm = np.asarray(im.resize((128, 128), Image.LANCZOS)).copy()
    ys, xs = np.nonzero(sm[..., 3] > 0)
    return sm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def tooth(d, root, tip, wroot, curve, small=False):
    """Răng nanh hình nón cong: chân (root) rộng wroot, cong về một phía (curve), mũi nhọn."""
    rx, ry = root
    tx, ty = tip
    n = 14
    left, right = [], []
    vx, vy = tx - rx, ty - ry
    L = (vx * vx + vy * vy) ** 0.5
    nx, ny = -vy / L, vx / L
    for k in range(n + 1):
        t = k / n
        bend = curve * 4 * t * (1 - t) * L * 0.25
        cx, cy = rx + vx * t + nx * bend, ry + vy * t + ny * bend
        w = wroot * (1 - t) ** 0.85 / 2
        left.append((cx + nx * w, cy + ny * w))
        right.append((cx - nx * w, cy - ny * w))
    body = left + right[::-1]
    d.polygon(P(body), fill=IVORY)
    shade = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(left, right)]
    d.polygon(P(shade + right[::-1]), fill=IVORY_D)
    # ánh sáng dọc thân (trên-trái)
    hl = [(a[0] * 0.65 + b[0] * 0.35, a[1] * 0.65 + b[1] * 0.35) for a, b in zip(left[1:-3], right[1:-3])]
    d.line(P(hl), fill=IVORY_L, width=int((1.4 if small else 2.2) * S), joint="curve")
    # chân răng (gốc màu xương ngả vàng) + vạch
    rootband = [left[0], left[2], right[2], right[0]]
    d.polygon(P(rootband), fill=BONE)
    d.line(P([left[2], right[2]]), fill=OL, width=int(1.2 * S))
    d.line(P(body + [body[0]]), fill=OL, width=int(2.2 * S), joint="curve")
    return left[1], right[1]


def rang_ca_sau():
    im, d = canvas()
    # dây da chéo phía trên
    cord = [(20, 14), (40, 34), (64, 42), (88, 34), (108, 14)]
    d.line(P(cord), fill=OL, width=int(6 * S), joint="curve")
    d.line(P(cord), fill=LEATHER, width=int(3.4 * S), joint="curve")
    # 2 răng nhỏ hai bên, răng to giữa
    tooth(d, (38, 36), (30, 80), 16, -0.5, small=True)
    tooth(d, (90, 36), (98, 80), 16, 0.5, small=True)
    tooth(d, (64, 44), (60, 122), 32, -0.6)
    # vòng dây quấn chân mỗi răng
    for x, y, w in ((38, 37, 9), (90, 37, 9), (64, 47, 15)):
        d.rounded_rectangle(P([(x - w, y - 3.2), (x + w, y + 3.2)]), radius=2 * S, fill=LEATHER_D, outline=OL, width=int(1.6 * S))
        d.line(P([(x - w + 2, y - 1), (x + w - 2, y - 1)]), fill=LEATHER, width=int(1.2 * S))
    return crop(im)


TERRA, TERRA_L, TERRA_D = hx("A0703A"), hx("C9873A"), hx("7A5230")
RED, RED_D, CORD = hx("B8322A"), hx("8E3B32"), hx("B9A27E")
PAPER = hx("EAD9B5")


def vo_ruou():
    im, d = canvas()
    # thân vò: vai rộng, đáy thu
    body = [(46, 34), (82, 34), (100, 48), (106, 66), (102, 88), (92, 106), (80, 116), (48, 116), (36, 106),
            (26, 88), (22, 66), (28, 48)]
    d.polygon(P(body), fill=TERRA)
    shade = [(64, 34), (82, 34), (100, 48), (106, 66), (102, 88), (92, 106), (80, 116), (64, 116), (84, 96), (90, 70)]
    d.polygon(P(shade), fill=TERRA_D)
    d.polygon(P([(34, 52), (44, 42), (52, 44), (40, 60), (34, 80), (30, 72)]), fill=TERRA_L)  # sáng trên-trái
    d.line(P([(30, 92), (98, 92)]), fill=TERRA_D, width=int(1.6 * S))  # vạch men
    d.line(P(body + [body[0]]), fill=OL, width=int(2.4 * S), joint="curve")
    # cổ vò
    d.polygon(P([(48, 26), (80, 26), (82, 36), (46, 36)]), fill=TERRA)
    d.polygon(P([(68, 26), (80, 26), (82, 36), (68, 36)]), fill=TERRA_D)
    d.line(P([(48, 26), (80, 26), (82, 36), (46, 36), (48, 26)]), fill=OL, width=int(2.0 * S))
    # nút vải đỏ phồng trên miệng + dây buộc + đuôi vải rủ
    cap = [(40, 26), (44, 14), (56, 6), (72, 6), (84, 14), (88, 26), (76, 30), (52, 30)]
    d.polygon(P(cap), fill=RED)
    d.polygon(P([(64, 6), (72, 6), (84, 14), (88, 26), (76, 30), (66, 30)]), fill=RED_D)
    d.line(P([(50, 12), (58, 8)]), fill=hx("E5352B"), width=int(2 * S))
    d.line(P(cap + [cap[0]]), fill=OL, width=int(2.2 * S), joint="curve")
    d.polygon(P([(84, 26), (94, 36), (92, 44), (86, 40), (80, 30)]), fill=RED_D, outline=OL, width=int(1.6 * S))
    d.line(P([(42, 27), (86, 27)]), fill=OL, width=int(4.2 * S))
    d.line(P([(42, 27), (86, 27)]), fill=CORD, width=int(2.0 * S))
    # nhãn giấy đỏ hình thoi + chữ 酒
    lab = [(64, 46), (88, 70), (64, 94), (40, 70)]
    d.polygon(P(lab), fill=RED, outline=OL, width=int(1.8 * S))
    font = ImageFont.truetype(FONT_CJK, int(34 * S))
    d.text((64 * S, 71 * S), "酒", font=font, fill=PAPER, anchor="mm")
    return crop(im)


ICONS = {"rang_ca_sau": rang_ca_sau, "vo_ruou": vo_ruou}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for iid, fn in ICONS.items():
        cell = add_outer_outline(MI.place(fn(), 128, 112), 2)
        c2, c1 = MI.finish(cell, 64)
        Image.fromarray(c2, "RGBA").save(OUT / f"icon_{iid}@2x.png")
        Image.fromarray(c1, "RGBA").save(OUT / f"icon_{iid}.png")
        print(iid)


if __name__ == "__main__":
    main()
