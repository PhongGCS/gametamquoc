"""xuzhou_walls.py — bộ tường + cổng Từ Châu (skin `xuzhou`), 0 credit.

Lấy hình học GĐ1 (prop_wall_town / _v / prop_wall_corner / prop_gate), giữ nguyên cỡ ô, pivot, nhịp lặp:
- đổi họ đất vàng-nâu -> họ ĐÁ XÁM (lát đá trong thành #B7AFA0 …), mái giữ xám lam;
- kẻ mạch gạch đá 32×16 (1x) trên mặt tường (neo x=0 -> ô 384 vẫn lặp liền);
- cổng: biển 徐州 (nền xanh đậm #1F4E5F, viền vàng #D4A537, chữ vàng, font LXGW WenKai TC — OFL) trên vòm cửa,
  2 cờ dọc xanh ngọc #2E8B57 chữ 徐 (cờ Từ Châu, phe nhà Hán).
Chạy: tools/py tools/xuzhou_walls.py (cwd = art/gd2/map_v4)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
ART = HERE.parents[1]
CL = ART.parent / "client/assets/sprites"
OUT = HERE / "sprites"; OUT.mkdir(exist_ok=True)
FONT = str(ART / "ui/fonts/lxgwwenkaitc/LXGWWenKaiTC-Medium.ttf")
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide, snap_to_palette  # noqa: E402
PAL = palette_from_style_guide()[1]


def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


STONE = {  # đất -> đá xám
    "DCB17F": "B7AFA0", "DCC394": "D0CBC1", "F3DFA8": "D8D2C4", "FFE2B0": "E6E2D9", "F2C9A0": "D0CBC1",
    "CDA374": "A39F97", "CEA787": "B4B0A8", "C9A66B": "B4B0A8", "B9A27E": "A39F97", "D9A27A": "B4B0A8",
    "C69268": "9C8F85", "C18D60": "9C8F85", "B98A5E": "9C8F85", "BD815D": "A39F97", "C39072": "A39F97", "D39464": "A39F97",
    "A98764": "8C8579", "976B52": "6E6A62", "83604F": "6E6A62", "846B59": "6E6A62", "7A5230": "6E6A62",
}
FACE = {hx(c) for c in ("B7AFA0", "B4B0A8", "D0CBC1")}
JOINT = hx("8C8579"); JOINT_HI = hx("D0CBC1")


def remap(a, table):
    out = a.copy()
    for s, d in table.items():
        m = np.all(out[..., :3] == hx(s), -1) & (out[..., 3] > 0)
        out[m, :3] = hx(d)
    return out


def bricks(a, region=None, bw=32, bh=16, y0=0):
    """Kẻ mạch gạch đá lên các điểm màu mặt tường (FACE). region = mask bool tuỳ chọn."""
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    row = (yy - y0) // bh
    hor = ((yy - y0) % bh) == 0
    ver = ((xx + (row % 2) * (bw // 2)) % bw) == 0
    face = np.zeros((H, W), bool)
    for c in FACE:
        face |= np.all(a[..., :3] == c, -1)
    face &= a[..., 3] > 0
    if region is not None:
        face &= region
    out = a.copy()
    out[face & (hor | ver), :3] = JOINT
    # viền sáng dưới mạch ngang (nổi khối nhẹ)
    hi = np.roll(face & hor, 1, 0) & face & ~hor & ~ver
    out[hi, :3] = JOINT_HI
    return out


def save(a, name):
    Image.fromarray(a, "RGBA").save(OUT / f"{name}.png")
    ys, xs = np.nonzero(a[..., 3] > 0)
    print(name, a.shape[1], a.shape[0], "bbox", xs.min(), ys.min(), xs.max(), ys.max())


def text(ch, px, fill, stroke=None, sw=0):
    f = ImageFont.truetype(FONT, px)
    im = Image.new("RGBA", (px * 3, px * 3), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((px // 2, px // 2), ch, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im.crop(im.getbbox())


def load(n):
    return np.asarray(Image.open(CL / f"{n}.png").convert("RGBA")).copy()


def walls():
    a = remap(load("prop_wall_town"), STONE)
    # mặt tường ngang: từ chân lỗ châu mai xuống đáy; neo mạch theo đáy (377) để đều
    reg = np.zeros(a.shape[:2], bool); reg[250:, :] = True
    save(bricks(a, reg, y0=378 % 16), "prop_wall_xuzhou")
    v = remap(load("prop_wall_town_v"), STONE)
    save(v, "prop_wall_xuzhou_v")
    c = remap(load("prop_wall_corner"), STONE)
    reg = np.zeros(c.shape[:2], bool); reg[200:, :] = True  # chỉ thân pháo đài, chừa lầu
    save(bricks(c, reg, y0=378 % 16), "prop_wall_xuzhou_corner")


def gate():
    a = remap(load("prop_gate"), STONE)
    # đốm đất cam trên mặt tường cổng -> đá (chừa cánh cửa gỗ)
    spots = remap(a, {"A46336": "8C8579", "BA7949": "9C8F85", "A9663E": "8C8579", "A7693C": "8C8579", "985E41": "6E6A62"})
    door = np.zeros(a.shape[:2], bool); door[370:505, 190:330] = True
    a[~door] = spots[~door]
    reg = np.zeros(a.shape[:2], bool); reg[350:, :] = True
    a = bricks(a, reg, y0=505 % 16)
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    # biển 徐州 ngang trên vòm cửa (vòm ~ y 375..500, x 195..325)
    bx0, by0, bx1, by1 = 212, 342, 300, 372
    d.rectangle((bx0 - 3, by0 - 3, bx1 + 3, by1 + 3), fill=hx("2A1A12"))
    d.rectangle((bx0 - 1, by0 - 1, bx1 + 1, by1 + 1), fill=hx("D4A537"))
    d.rectangle((bx0 + 2, by0 + 2, bx1 - 2, by1 - 2), fill=hx("1F4E5F"))
    t1 = text("徐", 24, hx("E8C547") + (255,)); t2 = text("州", 24, hx("E8C547") + (255,))
    cy = (by0 + by1) // 2
    im.alpha_composite(t1, (int((bx0 + bx1) / 2 - 4 - t1.width), cy - t1.height // 2))
    im.alpha_composite(t2, (int((bx0 + bx1) / 2 + 4), cy - t2.height // 2))
    # 2 cờ dọc xanh ngọc treo trên mặt tường hai bên cửa
    for cx in (110, 410):
        x0, x1, y0, y1 = cx - 17, cx + 17, 362, 452
        d.rectangle((x0 - 2, y0 - 6, x1 + 2, y0 - 2), fill=hx("6B3A22"), outline=hx("2A1A12"))
        d.polygon([(x0, y0), (x1, y0), (x1, y1), (cx, y1 - 12), (x0, y1)], fill=hx("2E8B57"), outline=hx("2A1A12"))
        d.line((x0 + 3, y0 + 2, x0 + 3, y1 - 4), fill=hx("60CA8F"), width=2)
        d.line((x0 + 1, y0 + 4, x1 - 1, y0 + 4), fill=hx("D4A537"), width=2)
        t = text("徐", 26, hx("E8C547") + (255,), hx("2A1A12"), 2)
        im.alpha_composite(t, (cx - t.width // 2, y0 + 16))
    a = np.asarray(im).copy()
    a[..., :3] = snap_to_palette(a[..., :3], a[..., 3], PAL)
    a[..., 3] = np.where(a[..., 3] > 0, 255, 0)
    save(a, "prop_gate_xuzhou")


if __name__ == "__main__":
    walls(); gate()
