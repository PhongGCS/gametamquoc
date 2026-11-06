"""quai_v7b: vẽ phụ kiện bằng script (0 credit), cùng khung ảnh rig đã căn (work/rgba/<code>_<dir>_a.png).
  - w_quat.png: quạt lông vũ của Trần Cung (cán dưới, lá quạt trên; dùng như vũ khí, grip ~0.82)
  - acc_cao_thuan_<dir>_shield.png: khiên Hãm Trận (đỏ sẫm, viền sắt đen, chữ 陷 font OFL) — gắn xương 'shield'
  - acc_tran_cung_<dir>_cape.png: không dùng (áo dài đã đủ)
  python tools/acc4.py"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
from acc import FONT, OUT, RG, hexc, layer, save, shade, shape  # noqa: E402

RED, IRON, GOLD, WOOD = hexc("#8E3B32"), hexc("#3A3A40"), hexc("#D4A537"), hexc("#6B3A22")


def ellipse_poly(cx, cy, rx, ry, n=48, top_round=False):
    import math
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def han_shield(im, x0, y0, x1, y1, glyph=True, back=False):
    """Khiên chữ nhật đầu tròn (kiểu Hán), nhìn trước (glyph) hoặc nhìn sau (gỗ + quai)."""
    w = x1 - x0
    r = w / 2
    import math
    top = [(x0 + r - r * math.cos(math.pi * i / 16), y0 + r - r * math.sin(math.pi * i / 16)) for i in range(17)]
    outer = top + [(x1, y1 - 18), (x1 - 18, y1), (x0 + 18, y1), (x0, y1 - 18)]
    if back:
        im = shape(im, outer, WOOD, shadow_poly=[(x0 + w * 0.55, y0), (x1, y0), (x1, y1), (x0 + w * 0.55, y1)])
        d = ImageDraw.Draw(im)
        m = (y0 + y1) / 2
        d.rectangle([x0 + 14, m - 14, x1 - 14, m + 14], fill=IRON + (255,), outline=OUT + (255,), width=5)
        return im
    im = shape(im, outer, IRON)
    k = 16
    inner = [(x0 + k + (r - k) - (r - k) * math.cos(math.pi * i / 16), y0 + k + (r - k) - (r - k) * math.sin(math.pi * i / 16)) for i in range(17)]
    inner += [(x1 - k, y1 - 18 - k), (x1 - 18 - k, y1 - k), (x0 + 18 + k, y1 - k), (x0 + k, y1 - 18 - k)]
    im = shape(im, inner, RED, shadow_poly=[(x0 + w * 0.6, y0), (x1, y0), (x1, y1), (x0 + w * 0.6, y1)])
    d = ImageDraw.Draw(im)
    for yy in (y0 + r * 0.9, y1 - 50):     # 2 nẹp sắt ngang
        d.rectangle([x0 + k, yy - 8, x1 - k, yy + 8], fill=IRON + (255,))
    if glyph:
        cx, cy = (x0 + x1) / 2, (y0 + r * 0.9 + y1 - 50) / 2
        sz = int(min(w * 0.62, (y1 - 50 - y0 - r * 0.9) * 0.75))
        d.text((cx, cy), "陷", font=ImageFont.truetype(FONT, sz), fill=GOLD + (255,), anchor="mm",
               stroke_width=3, stroke_fill=OUT + (255,))
    return im


def side_shield(im, x0, y0, x1, y1):
    """Khiên nhìn nghiêng (quay phải): mặt khiên hẹp, cong; viền sắt + dải đỏ."""
    w = x1 - x0
    outer = [(x0 + w * 0.3, y0), (x1, y0 + 30), (x1, y1 - 30), (x0 + w * 0.3, y1), (x0, y1 - 40), (x0, y0 + 40)]
    im = shape(im, outer, IRON)
    inner = [(x0 + w * 0.42, y0 + 18), (x1 - 14, y0 + 42), (x1 - 14, y1 - 42), (x0 + w * 0.42, y1 - 18)]
    im = shape(im, inner, RED, shadow_poly=[(x0 + w * 0.42, y0 + 18), (x0 + w * 0.6, y0 + 24), (x0 + w * 0.6, y1 - 24), (x0 + w * 0.42, y1 - 18)])
    d = ImageDraw.Draw(im)
    cy = (y0 + y1) / 2
    d.ellipse([x1 - 60, cy - 26, x1 - 8, cy + 26], fill=GOLD + (255,), outline=OUT + (255,), width=5)
    return im


def fan():
    """Quạt lông vũ: lá quạt bầu dục trắng ngà (gân xám), chuôi vàng, cán gỗ dài + tua xanh lam."""
    W, H = 360, 900
    im = layer((W, H))
    im = shape(im, [(158, 470), (202, 470), (198, 880), (162, 880)], WOOD)
    im = shape(im, ellipse_poly(180, 250, 150, 225), hexc("#EFE8D8"),
               shadow_poly=[(180, 0), (360, 0), (360, 480), (180, 480)])
    d = ImageDraw.Draw(im)
    for i in range(-4, 5):                 # gân lông
        d.line([(180, 455), (180 + i * 30, 70 + abs(i) * 18)], fill=hexc("#B9A27E") + (255,), width=6)
    im = shape(im, [(140, 430), (220, 430), (232, 500), (128, 500)], GOLD)
    im = shape(im, [(170, 880), (190, 880), (204, 896), (156, 896)], hexc("#3A6EA5"))
    bb = im.getbbox()
    im = im.crop((0, 0, W, bb[3]))
    im.save(RG / "w_quat.png")
    print("w_quat", im.size)


if __name__ == "__main__":
    fan()
    sz = {d: Image.open(RG / f"cao_thuan_{d}_a.png").size for d in ("down", "up", "side")}
    save(han_shield(layer(sz["down"]), 585, 640, 785, 960), "cao_thuan_down_shield")
    save(han_shield(layer(sz["up"]), 100, 640, 290, 950, back=True), "cao_thuan_up_shield")
    save(side_shield(layer(sz["side"]), 525, 600, 640, 930), "cao_thuan_side_shield")
