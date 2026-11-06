"""terrain_v6.py — terrain vùng 6 (0 credit), hàm terrain_v2 (map_v2) + strokes (terrain_v5):
nhiễu tuần hoàn + hình quấn 9 bản dời, vẽ 1024 -> 512 -> ép bảng §6. Liền mép theo cách dựng.
  xinye (phố đất thành Tân Dã) · bowang (đồi cỏ khô lau sậy Bác Vọng Pha) · changban (dốc đất Trường Bản)
  tools/py tools/terrain_v6.py sprites
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terrain_v2 import (S, fbm, finish, hexrgb, layer, palette_from_style_guide, seam_ratio,  # noqa: E402
                        speckle, tones, tufts, wrap)
from terrain_v5 import strokes  # noqa: E402

H = hexrgb


def xinye(rnd):
    """Phố đất Tân Dã: đường đất nện #C9A66B, mảng sáng #D8C3A0 / tối #B98A5E, vài phiến đá lát lẻ, vệt bánh xe, rơm vụn, cỏ khe."""
    img = tones("#C9A66B", [("#D8C3A0", 0.95), ("#B98A5E", 1.3), ("#C8A866", 1.6)], 601, 140)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for y0 in (240, 700):     # 2 cặp vết bánh xe chạy ngang (chu kỳ S)
        for off in (-22, 22):
            pts = [(x, y0 + off + 16 * math.sin(2 * math.pi * x / S * 2 + y0)) for x in range(-8, S + 9, 8)]
            for dy in (-S, 0, S):
                d.line([(p[0], p[1] + dy) for p in pts], fill=H("#A0703A"), width=12)
                d.line([(p[0], p[1] + dy - 4) for p in pts], fill=H("#D8C3A0"), width=3)
    # phiến đá lát lẻ (cụm 2–4 phiến chữ nhật bo)
    for _ in range(12):
        cx, cy = rnd.uniform(0, S), rnd.uniform(0, S)
        for _ in range(rnd.randint(2, 4)):
            x, y = cx + rnd.uniform(-40, 40), cy + rnd.uniform(-24, 24)
            w, h = rnd.uniform(34, 52), rnd.uniform(20, 28)
            def f(d, dx, dy, x=x, y=y, w=w, h=h):
                d.rounded_rectangle((x + dx - w / 2, y + dy - h / 2 + 3, x + dx + w / 2, y + dy + h / 2 + 3), 6, fill=H("#8C8579"))
                d.rounded_rectangle((x + dx - w / 2, y + dy - h / 2, x + dx + w / 2, y + dy + h / 2), 6, fill=H("#B7AFA0"))
                d.line((x + dx - w / 2 + 6, y + dy - h / 2 + 4, x + dx + w / 4, y + dy - h / 2 + 4), fill=H("#D0CBC1"), width=3)
            wrap(d, f)
    strokes(d, rnd, 60, [H("#E0B23A"), H("#B9A27E")], 16, 3)
    speckle(im, rnd, 24, [H("#A89A7E"), H("#9C8F85")], 3, 7)
    tufts(im, rnd, 22, [H("#6AA04B"), H("#708A40")], 12)
    return im


def bowang(rnd):
    """Đồi cỏ khô Bác Vọng Pha: cỏ khô vàng nhạt #D8C3A0/#E1BD6F + chòm lau sậy (nét đứng dài, bông lau #EFE8D8), mảng đất đồi #A89A7E."""
    img = tones("#C8A866", [("#D8C3A0", 0.8), ("#E1BD6F", 1.15), ("#B9A27E", 1.45)], 611, 150)
    bare = fbm(617, 120) > 1.5
    layer(img, bare, H("#A89A7E"))
    layer(img, fbm(618, 60) > 2.1, H("#9C8F85"))
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    grass = ~bare
    strokes(d, rnd, 700, [H("#B9A27E"), H("#C9A35A")], 14, 3, ang=-math.pi / 2 + 0.35, mask=grass)
    strokes(d, rnd, 500, [H("#EAD9B5"), H("#E1BD6F")], 12, 3, ang=-math.pi / 2 - 0.3, mask=grass)
    # chòm lau sậy: 6–10 thân đứng cao, bông lau trắng ngà ở ngọn
    reed = fbm(619, 90) > 0.6
    k = 0
    while k < 34:
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if not (reed[int(y), int(x)] and grass[int(y), int(x)]): continue
        k += 1
        stems = [(rnd.uniform(-18, 18), rnd.uniform(34, 56), rnd.uniform(-0.25, 0.25)) for _ in range(rnd.randint(6, 10))]
        def f(d, dx, dy, x=x, y=y, stems=stems):
            for ox, L, a in stems:
                x0, y0 = x + ox + dx, y + dy; x1, y1 = x0 + math.sin(a) * L, y0 - math.cos(a) * L
                d.line((x0, y0, x1, y1), fill=H("#A87B2E"), width=5)
                d.line((x0, y0, x1, y1), fill=H("#C9A35A"), width=3)
            for ox, L, a in stems:
                x1, y1 = x + ox + dx + math.sin(a) * L, y + dy - math.cos(a) * L
                d.ellipse((x1 - 5, y1 - 9, x1 + 5, y1 + 3), fill=H("#C7C3BA"))
                d.ellipse((x1 - 4, y1 - 9, x1 + 3, y1 + 1), fill=H("#EFE8D8"))
        wrap(d, f)
    speckle(im, rnd, 18, [H("#A89A7E"), H("#9C8F85")], 4, 9)
    return im


def changban(rnd):
    """Dốc đất Trường Bản: đất nâu đỏ #B98A5E, mảng #C9A66B / #A0703A, bậc dốc xói (cung ngang tối + mép sáng), sỏi đá, cỏ dại xanh úa."""
    img = tones("#B98A5E", [("#C9A66B", 0.85), ("#A0703A", 1.3), ("#A89A7E", 1.7)], 621, 150)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    # bậc dốc: đường đồng mức lượn ngang (gờ đất xói), chu kỳ S theo x
    for i, y0 in enumerate((230, 720)):
        amp, ph = rnd.uniform(18, 30), rnd.uniform(0, 6.28)
        pts = [(x, y0 + amp * math.sin(2 * math.pi * x / S * (1 + i % 2) + ph) + 10 * math.sin(2 * math.pi * x / S * 5 + ph)) for x in range(-8, S + 9, 8)]
        for dy in (-S, 0, S):
            d.line([(p[0], p[1] + dy + 6) for p in pts], fill=H("#8A5A34"), width=10)
            d.line([(p[0], p[1] + dy) for p in pts], fill=H("#A0703A"), width=6)
            d.line([(p[0], p[1] + dy - 6) for p in pts], fill=H("#D8C3A0"), width=3)
    # rãnh xói dọc ngắn (nước mưa chảy xuống dốc)
    strokes(d, rnd, 40, [H("#A0703A"), H("#8A5A34")], 30, 4, ang=math.pi / 2)
    speckle(im, rnd, 40, [H("#A89A7E"), H("#9C8F85"), H("#8C8579")], 4, 10)
    tufts(im, rnd, 30, [H("#708A40"), H("#6AA04B"), H("#B9A27E")], 14)
    return im


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([xinye, bowang, changban]):
        a = finish(fn(random.Random(606 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        sx, sy = seam_ratio(a)
        print(f"terrain_{fn.__name__}: nối ngang {sx:.2f} dọc {sy:.2f}")


if __name__ == "__main__":
    main()
