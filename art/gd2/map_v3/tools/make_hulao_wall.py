"""make_hulao_wall.py — tường ải Hổ Lao (vẽ bằng thuật toán theo gạch cánh cổng prop_hulao_gate), 0 credit.
  prop_hulao_wall.png  ô 384: đoạn nối lặp ngang liền mép bước 384 (tường phủ kín bề ngang, cao 203 = cánh cổng)
  prop_hulao_wall_corner.png ô 384: pháo đài góc nhìn thẳng (khối gạch to hơn tường) + lầu canh thu nhỏ từ lầu cổng.
Vẽ ở @2x rồi thu 1x (finish_cell: mép sắc + bảng §6)."""
import random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import finish_cell, add_outer_outline
from proc_terrain import hexrgb
OUT, MORTAR, DARK = hexrgb("#2A1A12"), hexrgb("#5A4632"), hexrgb("#442119")
FILL, ALT, HI, SH, LEDGE = hexrgb("#927D6F"), hexrgb("#846B59"), hexrgb("#A89A7E"), hexrgb("#69605A"), hexrgb("#D8C3A0")
C2 = 768; BASE = C2 - 19           # đáy (pivot cách đáy 8 px ở 1x)

def wall_block(d, x0, x1, y0, y1, period=96, notch=36, seed=1, edges=False):
    """Khối tường: lan can răng cưa (y0..y0+70) + gờ + thân gạch tới y1. edges=True: viền 2 mép trái/phải."""
    rnd = random.Random(seed)
    py = y0 + 70
    d.rectangle([x0, y0, x1, y1], fill=FILL)
    # răng cưa: lõm trong suốt
    for k in range((x1 - x0) // period + 1):
        nx = x0 + k * period + (period - notch) // 2 + period // 2
        if nx + notch <= x1 - (8 if edges else 0) and nx >= x0 + (8 if edges else 0):
            d.rectangle([nx, y0, nx + notch, y0 + 26], fill=(0, 0, 0, 0))
            d.line([nx - 2, y0, nx - 2, y0 + 28, nx + notch + 2, y0 + 28, nx + notch + 2, y0], fill=OUT, width=4)
    # đường viền đỉnh răng
    for k in range((x1 - x0) // period + 2):
        nx = x0 + k * period + (period - notch) // 2 + period // 2
        a, b = nx - period + notch + 2, nx - 2
        a, b = max(a, x0), min(b, x1)
        if b > a: d.line([a, y0 + 1, b, y0 + 1], fill=OUT, width=4)
    d.line([x0, y0 + 30, x1, y0 + 30], fill=HI, width=3)            # mặt trên lan can sáng
    d.rectangle([x0, py - 4, x1, py + 3], fill=LEDGE)              # gờ
    d.line([x0, py + 5, x1, py + 5], fill=DARK, width=4)
    d.rectangle([x0, py + 8, x1, py + 18], fill=SH)                # bóng dưới gờ
    # gạch
    rh = 32; r = 0; y = py + 18
    while y < y1 - 4:
        off = (period // 2) if r % 2 else 0
        for k in range(-1, (x1 - x0) // period + 2):
            bx = x0 + k * period + off
            col = ALT if rnd.random() < 0.18 else FILL
            d.rectangle([bx + 2, y + 2, bx + period - 2, min(y + rh - 2, y1)], fill=col)
            d.line([bx + 4, y + 4, bx + period - 8, y + 4], fill=HI, width=2)
        d.line([x0, y, x1, y], fill=MORTAR, width=3)
        for k in range(-1, (x1 - x0) // period + 2):
            bx = x0 + k * period + off
            if x0 <= bx <= x1: d.line([bx, y, bx, min(y + rh, y1)], fill=MORTAR, width=3)
        y += rh; r += 1
    d.rectangle([x0, y1 - 14, x1, y1], fill=SH)                    # chân tường tối
    d.line([x0, y1 - 1, x1, y1 - 1], fill=OUT, width=4)
    if edges:
        d.line([x0 + 1, y0, x0 + 1, y1], fill=OUT, width=4); d.line([x1 - 1, y0, x1 - 1, y1], fill=OUT, width=4)

def tile_wall():
    im = Image.new("RGBA", (C2 * 3, C2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    wall_block(d, 0, C2 * 3 - 1, BASE - 406, BASE, seed=4)     # vẽ 3 ô liền, lấy ô giữa = liền mép (mọi chu kỳ chia hết 768)
    # mỗi ô 1 trụ gia cố ở giữa (như prop_wall_town) để nhịp lặp không đều đơn điệu
    for cx in (C2 // 2, C2 + C2 // 2, 2 * C2 + C2 // 2):
        d.rectangle([cx - 30, BASE - 336, cx + 30, BASE], fill=HI)
        d.line([cx - 30, BASE - 336, cx - 30, BASE], fill=MORTAR, width=4); d.line([cx + 30, BASE - 336, cx + 30, BASE], fill=MORTAR, width=4)
        d.rectangle([cx + 12, BASE - 334, cx + 28, BASE - 2], fill=FILL)
        for yy in range(BASE - 300, BASE, 64): d.line([cx - 28, yy, cx + 28, yy], fill=MORTAR, width=3)
        d.line([cx - 32, BASE - 1, cx + 32, BASE - 1], fill=OUT, width=4)
    a = np.asarray(im)[:, C2:2 * C2].copy()
    a[:BASE - 406 - 4] = 0
    return np.roll(a, 2, 0)          # khớp đáy = 375 ở 1x như pháo đài góc

def corner():
    im = Image.new("RGBA", (C2, C2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gate = Image.open("sprites/prop_hulao_gate@2x.png")
    pav = gate.crop((250, 236, 790, 640))                          # lầu cổng 2 tầng (không cờ)
    s = 340 / pav.width; pav = pav.resize((340, round(pav.height * s)), Image.LANCZOS)
    x0, x1, top = C2 // 2 - 200, C2 // 2 + 200, BASE - 470
    im.alpha_composite(pav, (C2 // 2 - 170, top - pav.height + 40))
    d = ImageDraw.Draw(im)
    blk = Image.new("RGBA", (C2, C2), (0, 0, 0, 0))
    wall_block(ImageDraw.Draw(blk), x0, x1, top, BASE, period=80, notch=32, seed=9, edges=True)
    b = np.asarray(blk).copy(); b[:, :x0] = 0; b[:, x1 + 1:] = 0
    im.alpha_composite(Image.fromarray(b))
    return np.asarray(im).copy()

for name, a in (("prop_hulao_wall", tile_wall()), ("prop_hulao_wall_corner", corner())):
    two, one = finish_cell(a, (384, 384))
    Image.fromarray(two).save(f"sprites/{name}@2x.png"); Image.fromarray(one).save(f"sprites/{name}.png")
    al = one[..., 3] > 128; ys, xs = np.nonzero(al)
    print(name, "nội dung", xs.min(), xs.max(), ys.min(), ys.max())
