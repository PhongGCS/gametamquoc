"""hanzhong_walls.py — bộ tường + cổng thành Hán Trung (skin `hanzhong`, thành Ngụy), 0 credit.
Hình học GĐ1 prop_wall_town / _v / prop_wall_corner / prop_gate (như guangzong/xuzhou/ye/xinye), giữ cỡ ô, pivot, nhịp lặp.
Thành Ngụy lạnh, nặng: đất GĐ1 -> ĐÁ XÁM ĐẬM (#8C8579 mặt, #6E6A62 bóng, #524D4A khe) — tối hơn hẳn Từ Châu (#B7AFA0) và Nghiệp (#A39F97 + tuyết);
mạch đá khối lớn 48×24 (1x, xây so le, neo đáy -> lặp liền); mái ngói xám lam -> NGÓI ĐEN than (#374C5A/#2B2A30); lầu cột đỏ -> sơn đen nâu.
Cổng: biển 漢中 (nền đen #2B2A30, viền đồng #C9873A, chữ vàng #E8C547) + 2 cờ dọc ĐEN chữ 魏 (viền lam đen #1F4E5F; KHÔNG tím).
Font LXGW WenKai TC Medium (OFL). Chạy: tools/py tools/hanzhong_walls.py (cwd = art/gd2/map_v7b)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xuzhou_walls as X  # noqa: E402
hx = X.hx
STONE = {  # đất GĐ1 -> đá xám đậm (áp 1 lần trên ảnh gốc)
    "DCB17F": "7F8287", "DCC394": "9C8F85", "F3DFA8": "9C8F85", "FFE2B0": "A39F97", "F2C9A0": "8C8579",
    "CDA374": "6E6A62", "CEA787": "7F8287", "C9A66B": "7F8287", "B9A27E": "6E6A62", "D9A27A": "7F8287",
    "C69268": "6E6A62", "C18D60": "6E6A62", "B98A5E": "6E6A62", "BD815D": "6E6A62", "C39072": "6E6A62", "D39464": "6E6A62",
    "A98764": "6E6A62", "976B52": "5F6365", "83604F": "5F6365", "846B59": "5F6365", "7A5230": "524D4A",
    "A46336": "6E6A62", "BA7949": "6E6A62", "A9663E": "6E6A62", "A7693C": "6E6A62", "985E41": "5F6365",
}
ROOF = {  # ngói xám lam -> ngói đen than
    "BDC3CA": "7F8287", "ACAEB1": "7F8287", "95B5BF": "5E6670", "85A1B0": "5E6670", "9AA3AD": "5E6670",
    "6E8087": "465054", "7F8287": "465054", "4F6B7A": "374C5A", "5F6365": "374C5A", "5E6670": "374C5A",
    "465054": "2B2A30", "3B585C": "2B2A30", "524D4A": "1F2024",
}
LACQ = {  # cột/xà sơn đỏ -> sơn đen nâu (lầu Ngụy)
    "D9433A": "6B3A22", "B8322A": "5C3024", "992B34": "502A1A", "8E3B32": "502A1A", "C2321F": "6B3A22", "E5352B": "8A5A34",
    "8A131F": "502A1A", "B61636": "5C3024", "8A2034": "502A1A", "6A2530": "442119", "E76A54": "8A5A34", "E56F5F": "8A5A34",
}
FACE = [hx(c) for c in ("7F8287", "6E6A62")]
JOINT, JOINT_HI = hx("524D4A"), hx("9C8F85")


def remap1(a, table):
    out = a.copy()
    ms = [(np.all(a[..., :3] == hx(s), -1) & (a[..., 3] > 0), hx(d)) for s, d in table.items()]
    for m, d in ms:
        out[m, :3] = d
    return out


def recolor(a):
    # mái trước (trên ảnh gốc), rồi đá trên ảnh gốc, chỉ ghi điểm chưa đổi -> không dây chuyền
    r = remap1(a, ROOF)
    roofm = np.any(r[..., :3] != a[..., :3], -1)
    s = remap1(a, STONE)
    out = np.where(roofm[..., None], r, s)
    return remap1(out, LACQ)


def ashlar(a, region, bw=48, bh=24, y0=0):
    """Mạch đá khối: ngang mỗi bh, dọc so le mỗi bw (neo x=0 -> ô 384 lặp liền vì 384 % 48 == 0)."""
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    row = (yy - y0) // bh
    hor = ((yy - y0) % bh) == 0
    ver = ((xx + (row % 2) * (bw // 2)) % bw) == 0
    face = np.zeros((H, W), bool)
    for c in FACE:
        face |= np.all(a[..., :3] == c, -1)
    face &= (a[..., 3] > 0) & region
    out = a.copy()
    out[face & (hor | ver), :3] = JOINT
    hi = np.roll(face & hor, 1, 0) & face & ~hor & ~ver
    out[hi, :3] = JOINT_HI
    # khối đá tối xen (hash theo ô gạch, tuần hoàn theo x 384)
    bx = ((xx + (row % 2) * (bw // 2)) // bw) % (384 // bw)
    h = (bx * 7 + row * 13) % 5
    dark = face & ~(hor | ver) & ~hi & (h == 0)
    out[dark & np.all(a[..., :3] == hx("7F8287"), -1), :3] = hx("6E6A62")
    return out


def walls():
    a = recolor(X.load("prop_wall_town"))
    reg = np.zeros(a.shape[:2], bool); reg[250:, :] = True
    X.save(ashlar(a, reg, y0=378 % 24), "prop_wall_hanzhong")
    X.save(recolor(X.load("prop_wall_town_v")), "prop_wall_hanzhong_v")
    c = recolor(X.load("prop_wall_corner"))
    reg = np.zeros(c.shape[:2], bool); reg[200:, :] = True
    X.save(ashlar(c, reg, y0=378 % 24), "prop_wall_hanzhong_corner")


def gate():
    a = recolor(X.load("prop_gate"))
    door = np.zeros(a.shape[:2], bool); door[370:505, 190:330] = True
    reg = np.zeros(a.shape[:2], bool); reg[350:, :] = True
    s = ashlar(a, reg & ~door, y0=505 % 24)
    im = Image.fromarray(s, "RGBA"); d = ImageDraw.Draw(im)
    bx0, by0, bx1, by1 = 212, 342, 300, 372
    d.rectangle((bx0 - 3, by0 - 3, bx1 + 3, by1 + 3), fill=hx("2A1A12"))
    d.rectangle((bx0 - 1, by0 - 1, bx1 + 1, by1 + 1), fill=hx("C9873A"))
    d.rectangle((bx0 + 2, by0 + 2, bx1 - 2, by1 - 2), fill=hx("2B2A30"))
    t1 = X.text("漢", 24, hx("E8C547") + (255,)); t2 = X.text("中", 24, hx("E8C547") + (255,))
    cy = (by0 + by1) // 2
    im.alpha_composite(t1, (int((bx0 + bx1) / 2 - 4 - t1.width), cy - t1.height // 2))
    im.alpha_composite(t2, (int((bx0 + bx1) / 2 + 4), cy - t2.height // 2))
    for cx in (110, 410):
        x0, x1, y0, y1 = cx - 17, cx + 17, 362, 452
        d.rectangle((x0 - 2, y0 - 6, x1 + 2, y0 - 2), fill=hx("5A3A22"), outline=hx("2A1A12"))
        d.polygon([(x0, y0), (x1, y0), (x1, y1), (cx, y1 - 12), (x0, y1)], fill=hx("2B2A30"), outline=hx("2A1A12"))
        d.line((x0 + 3, y0 + 2, x0 + 3, y1 - 4), fill=hx("465054"), width=2)
        d.line((x0 + 1, y0 + 4, x1 - 1, y0 + 4), fill=hx("1F4E5F"), width=3)
        d.line((x1 - 2, y0 + 6, x1 - 2, y1 - 2), fill=hx("1F4E5F"), width=2)
        t = X.text("魏", 24, hx("EFE8D8") + (255,), hx("2A1A12"), 2)
        im.alpha_composite(t, (cx - t.width // 2, y0 + 18))
    a = np.asarray(im).copy()
    a[..., :3] = X.snap_to_palette(a[..., :3], a[..., 3], X.PAL)
    a[..., 3] = np.where(a[..., 3] > 0, 255, 0)
    X.save(a, "prop_gate_hanzhong")


if __name__ == "__main__":
    walls(); gate()
