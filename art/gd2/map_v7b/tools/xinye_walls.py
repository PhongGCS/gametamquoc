"""xinye_walls.py — bộ tường + cổng thành Tân Dã (skin `xinye`), 0 credit.
Hình học GĐ1 prop_wall_town / _v / prop_wall_corner / prop_gate (như guangzong/xuzhou/ye), giữ cỡ ô, pivot, nhịp lặp.
Thành nhỏ của Lưu Bị: tường ĐẤT NỆN nâu (hoàng thổ sẫm hơn GĐ1) + mũ tường/mái lầu LỢP TRANH (thay ngói xám lam),
kẻ lớp đất nện ngang (mạch nện 24 px, neo đáy -> lặp liền) + đầu cọc gỗ ván khuôn.
Cổng: biển 新野 (nền xanh đậm #1F4E5F, viền vàng #D4A537, chữ vàng) + 2 cờ dọc ngọc bích #2E8B57 chữ 劉 (font LXGW WenKai TC — OFL).
Chạy: tools/py tools/xinye_walls.py (cwd = art/gd2/map_v7b)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xuzhou_walls as X  # noqa: E402
hx = X.hx
EARTH = {  # đất GĐ1 -> đất nện nâu Tân Dã
    "DCB17F": "C9A66B", "DCC394": "D8C3A0", "F3DFA8": "DCC394", "FFE2B0": "EAD9B5", "F2C9A0": "D8C3A0",
    "CDA374": "B98A5E", "CEA787": "B98A5E", "C9A66B": "B98A5E", "B9A27E": "A98764", "D9A27A": "C69268",
    "C69268": "A0703A", "C18D60": "A0703A", "B98A5E": "A0703A", "BD815D": "B98A5E", "C39072": "B98A5E", "D39464": "B98A5E",
    "A98764": "976B52", "976B52": "7A5230", "83604F": "7A5230", "846B59": "7A5230", "7A5230": "5A3A22",
    "A46336": "976B52", "BA7949": "A0703A", "A9663E": "976B52", "A7693C": "976B52", "985E41": "7A5230",
}
THATCH = {  # ngói xám lam -> rơm rạ
    "BDC3CA": "E0B23A", "95B5BF": "E0B23A", "85A1B0": "C9A35A", "ACAEB1": "E0B23A", "9AA3AD": "C9A35A",
    "6E8087": "C9A35A", "7F8287": "C9A35A", "4F6B7A": "A87B2E", "5F6365": "A87B2E", "5E6670": "A87B2E",
    "465054": "7A5230", "3B585C": "7A5230", "524D4A": "6B4A22",
}
FACE = [hx(c) for c in ("C9A66B", "B98A5E", "D8C3A0")]
JOINT, JOINT_HI = hx("A0703A"), hx("DCC394")


def remap1(a, table):
    out = a.copy()
    ms = [(np.all(a[..., :3] == hx(s), -1) & (a[..., 3] > 0), hx(d)) for s, d in table.items()]
    for m, d in ms:
        out[m, :3] = d
    return out


def strata(a, region, bh=24, y0=0, post=96, xoff=0):
    """lớp đất nện: mạch ngang mỗi bh px + lỗ đầu cọc ván khuôn (đốm gỗ tối 4×3) dọc mạch, cách post px."""
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    face = np.zeros((H, W), bool)
    for c in FACE:
        face |= np.all(a[..., :3] == c, -1)
    face &= (a[..., 3] > 0) & region
    hor = ((yy - y0) % bh) == 0
    out = a.copy()
    out[face & hor, :3] = JOINT
    hi = np.roll(face & hor, 1, 0) & face & ~hor
    out[hi, :3] = JOINT_HI
    row = (yy - y0) // bh
    px = (xx - xoff + (row % 2) * (post // 2)) % post
    hole = face & (px < 5) & (((yy - y0) % bh) >= 1) & (((yy - y0) % bh) <= 4)
    out[hole, :3] = hx("5A3A22")
    rim = face & (px == 5) & (((yy - y0) % bh) >= 1) & (((yy - y0) % bh) <= 4)
    out[rim, :3] = hx("8A5A34")
    return out


def recolor(a):
    return remap1(remap1(a, EARTH), THATCH)


def walls():
    a = recolor(X.load("prop_wall_town"))
    reg = np.zeros(a.shape[:2], bool); reg[256:370, :] = True
    X.save(strata(a, reg, y0=378 % 24), "prop_wall_xinye")
    X.save(recolor(X.load("prop_wall_town_v")), "prop_wall_xinye_v")
    c = recolor(X.load("prop_wall_corner"))
    reg = np.zeros(c.shape[:2], bool); reg[220:370, :] = True
    X.save(strata(c, reg, y0=378 % 24), "prop_wall_xinye_corner")


def gate():
    a = recolor(X.load("prop_gate"))
    door = np.zeros(a.shape[:2], bool); door[370:505, 190:330] = True
    reg = np.zeros(a.shape[:2], bool); reg[350:500, :] = True
    s = strata(a, reg & ~door, y0=505 % 24, post=128, xoff=8)
    im = Image.fromarray(s, "RGBA"); d = ImageDraw.Draw(im)
    bx0, by0, bx1, by1 = 212, 342, 300, 372
    d.rectangle((bx0 - 3, by0 - 3, bx1 + 3, by1 + 3), fill=hx("2A1A12"))
    d.rectangle((bx0 - 1, by0 - 1, bx1 + 1, by1 + 1), fill=hx("D4A537"))
    d.rectangle((bx0 + 2, by0 + 2, bx1 - 2, by1 - 2), fill=hx("1F4E5F"))
    t1 = X.text("新", 24, hx("E8C547") + (255,)); t2 = X.text("野", 24, hx("E8C547") + (255,))
    cy = (by0 + by1) // 2
    im.alpha_composite(t1, (int((bx0 + bx1) / 2 - 4 - t1.width), cy - t1.height // 2))
    im.alpha_composite(t2, (int((bx0 + bx1) / 2 + 4), cy - t2.height // 2))
    for cx in (110, 410):
        x0, x1, y0, y1 = cx - 17, cx + 17, 362, 452
        d.rectangle((x0 - 2, y0 - 6, x1 + 2, y0 - 2), fill=hx("6B3A22"), outline=hx("2A1A12"))
        d.polygon([(x0, y0), (x1, y0), (x1, y1), (cx, y1 - 12), (x0, y1)], fill=hx("2E8B57"), outline=hx("2A1A12"))
        d.line((x0 + 3, y0 + 2, x0 + 3, y1 - 4), fill=hx("60CA8F"), width=2)
        d.line((x0 + 1, y0 + 4, x1 - 1, y0 + 4), fill=hx("D4A537"), width=2)
        t = X.text("劉", 26, hx("E8C547") + (255,), hx("2A1A12"), 2)
        im.alpha_composite(t, (cx - t.width // 2, y0 + 16))
    a = np.asarray(im).copy()
    a[..., :3] = X.snap_to_palette(a[..., :3], a[..., 3], X.PAL)
    a[..., 3] = np.where(a[..., 3] > 0, 255, 0)
    X.save(a, "prop_gate_xinye")


if __name__ == "__main__":
    walls(); gate()
