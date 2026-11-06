"""ye_walls.py — bộ tường + cổng thành Nghiệp phủ tuyết (skin `ye`), 0 credit.

Cùng cách bộ `xuzhou` (map_v4/tools/xuzhou_walls.py, chép sang tools/): hình học GĐ1 prop_wall_town / _v / prop_wall_corner / prop_gate
-> đổi họ đất sang đá xám + kẻ mạch gạch (hàm của xuzhou_walls) -> hạ 1 bậc tông đá (xám tối, lạnh hơn Từ Châu để tuyết nổi)
-> PHỦ TUYẾT mặt trên: mặt đi trên tường, mũ lỗ châu mai, mái lầu/ngói (mỗi tầng mái), đỉnh cột trụ.
   Tuyết #EFE8D8, lấp lánh #FFFFFF, mép dưới gợn sóng bóng #D8D2C4 + vạch #C7C3BA; giữ nguyên điểm viền #2A1A12.
   Mép gợn tuần hoàn theo ô (384 ngang / 384 dọc) -> tường vẫn lặp liền.
- cổng: biển 鄴 (nền đỏ son #B8322A, viền vàng #D4A537, chữ vàng #E8C547, font LXGW WenKai TC — OFL) + 2 cờ dọc đỏ chữ 袁 (phe Viên Thiệu), mũ tuyết trên cờ.
Giữ cỡ ô, pivot, cách ghép như guangzong/xuzhou. Chạy: tools/py tools/ye_walls.py (cwd = art/gd2/map_v5b)
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xuzhou_walls as X  # noqa: E402  (OUT = map_v5b/sprites)

hx = X.hx
DARK = {  # đá Từ Châu -> đá Nghiệp (tối 1 bậc); áp 1 lần trên ảnh gốc (không dây chuyền)
    "E6E2D9": "D0CBC1", "D8D2C4": "B4B0A8", "D0CBC1": "B4B0A8", "B7AFA0": "A39F97", "B4B0A8": "9C8F85",
    "A39F97": "8C8579", "9C8F85": "8C8579", "8C8579": "6E6A62",
}


def remap1(a, table):
    out = a.copy()
    masks = [(np.all(a[..., :3] == hx(s_), -1) & (a[..., 3] > 0), hx(d_)) for s_, d_ in table.items()]
    for m, d_ in masks:
        out[m, :3] = d_
    return out
ROOF = {hx(c) for c in ("4F6B7A", "6E8087", "5F6365", "465054", "85A1B0", "95B5BF", "5E6670", "3B585C", "BDC3CA", "7F8287", "524D4A")}
OUTL = hx("2A1A12")
SNOW, SNOW_SH, SNOW_LN, SPARK = hx("EFE8D8"), hx("D8D2C4"), hx("C7C3BA"), hx("FFFFFF")


def is_any(a, cols):
    m = np.zeros(a.shape[:2], bool)
    for c in cols:
        m |= np.all(a[..., :3] == c, -1)
    return m & (a[..., 3] > 0)


def wave(n, period, amp, seed):
    x = np.arange(n)
    return amp * (0.6 * np.sin(2 * math.pi * x / period * 3 + seed) + 0.4 * np.sin(2 * math.pi * x / period * 7 + seed * 2.3))


def paint_snow(a, mask, period_x=384, period_y=None, seed=0):
    """Phủ tuyết lên mask (bool); mép dưới mỗi cột có bóng + vạch; giữ điểm viền."""
    H, W = mask.shape
    out = a.copy()
    keep = np.all(a[..., :3] == OUTL, -1)
    m = mask & ~keep
    out[m, :3] = SNOW
    # mép dưới: điểm tuyết mà điểm ngay dưới không phải tuyết
    if period_y:
        below = np.roll(m, -1, 0)
    else:
        below = np.zeros_like(m); below[:-1] = m[1:]
    edge = m & ~below
    out[edge, :3] = SNOW_LN
    e2 = np.roll(edge, -1, 0) if period_y else np.zeros_like(m)
    if not period_y:
        e2[:-1] = edge[1:]
    out[m & e2, :3] = SNOW_SH
    # lấp lánh: lưới hash theo toạ độ tuần hoàn
    yy, xx = np.mgrid[0:H, 0:W]
    px = xx % period_x
    py = yy % (period_y or 10 ** 6)
    h = (px * 73856093 ^ py * 19349663 ^ seed * 83492791) % 97
    sp = m & ~edge & ~e2 & (h == 0)
    out[sp, :3] = SPARK
    return out


def cap_mask(a, roof_d=5, amp=2.0, period_x=384, seed=0, cols=ROOF, wrapy=False):
    """Mũ tuyết trên mỗi tầng mái/mũ châu mai: d hàng đầu của mỗi đoạn dọc màu mái (d gợn theo x)."""
    H, W = a.shape[:2]
    r = is_any(a, cols)
    dcol = np.clip(np.round(roof_d + wave(W, period_x, amp, seed)), 2, None).astype(int)
    m = np.zeros((H, W), bool)
    for x in range(W):
        col = r[:, x]
        y = 0
        while y < H:
            prev = col[y - 1] if (y > 0 or wrapy) else False
            if col[y] and not prev:
                # đỉnh 1 đoạn mái (bỏ đoạn quá ngắn)
                L = 0
                while y + L < H and col[y + L]:
                    L += 1
                if L >= 3:
                    k = min(dcol[x], max(2, L - 1))
                    m[max(0, y - 1):y + k, x] = True   # phủ cả 1 điểm viền trên (giữ viền ở paint)
                y += L
            else:
                y += 1
    return m & (a[..., 3] > 0)


def top_cap(a, d=6, amp=2.0, period_x=384, seed=0):
    """Mũ tuyết theo đỉnh từng cột (vật đứng riêng: cột trụ, lầu)."""
    H, W = a.shape[:2]
    op = a[..., 3] > 0
    dcol = np.clip(np.round(d + wave(W, period_x, amp, seed)), 2, None).astype(int)
    m = np.zeros((H, W), bool)
    for x in range(W):
        ys = np.nonzero(op[:, x])[0]
        if len(ys):
            m[ys[0]:ys[0] + 1 + dcol[x], x] = True
    return m & op


STONE_C = [hx(c) for c in ("D0CBC1", "B4B0A8", "A39F97", "9C8F85", "8C8579", "6E6A62")]


def stone_top(a, k=3, ymax=10 ** 6):
    """Mặt trên đá lộ trời (răng châu mai, gờ tường): điểm đá có điểm trong suốt/viền trong 3 hàng trên -> phủ k hàng."""
    st = is_any(a, STONE_C)
    open_ = (a[..., 3] == 0) | is_any(a, [hx(c) for c in ("2A1A12", "442119", "501E1A", "502A1A", "5C3024", "442D25")])
    top = np.zeros_like(st)
    for dy in (1, 2, 3):
        sh = np.zeros_like(open_); sh[dy:] = open_[:-dy]
        top |= st & sh
    m = top.copy()
    for dy in range(1, k):
        sh = np.zeros_like(top); sh[dy:] = top[:-dy]
        m |= sh & st
    m[ymax:] = False
    return m


def walls():
    # ---- ngang (384, lặp ngang)
    a = X.remap(X.load("prop_wall_town"), X.STONE)
    reg = np.zeros(a.shape[:2], bool); reg[250:, :] = True
    a = remap1(X.bricks(a, reg, y0=378 % 16), DARK)
    m = cap_mask(a, 4, 1.5, seed=1)
    walk = np.zeros(a.shape[:2], bool); walk[218:248, :] = True                 # mặt đi trên tường (giữa mũ tường và châu mai)
    m |= walk & (a[..., 3] > 0) & ~is_any(a, [OUTL])
    m |= top_cap(a, 5, 1.5, seed=2)
    a = paint_snow(a, m, seed=3)
    X.save(a, "prop_wall_ye")
    # ---- dọc (128×384, lặp dọc): cả dải mặt đi = tuyết, mũ trên mỗi răng châu mai
    v = remap1(X.remap(X.load("prop_wall_town_v"), X.STONE), DARK)
    band = is_any(v, [hx(c) for c in ("A39F97", "9C8F85", "8C8579", "B4B0A8", "6E6A62")])
    xs = np.nonzero(band.any(0))[0]
    walkv = np.zeros(v.shape[:2], bool)
    walkv[:, 34:100] = True                                                      # dải mặt đi giữa (theo ảnh: x≈36..98)
    m = (walkv & band) | cap_mask(v, 4, 0.0, seed=4, wrapy=True)
    v = paint_snow(v, m, period_x=128, period_y=384, seed=5)
    # tuyết dọc dải không được có mép-dưới ngang (dải liền dọc) -> sửa: mép chỉ ở mũ châu mai
    X.save(v, "prop_wall_ye_v")
    # ---- góc (pháo đài + lầu)
    c = X.remap(X.load("prop_wall_corner"), X.STONE)
    reg = np.zeros(c.shape[:2], bool); reg[200:, :] = True
    c = remap1(X.bricks(c, reg, y0=378 % 16), DARK)
    m = cap_mask(c, 6, 2.0, seed=6) | top_cap(c, 4, 1.0, seed=7) | stone_top(c, ymax=215)
    c = paint_snow(c, m, seed=8)
    X.save(c, "prop_wall_ye_corner")
    print("dải dọc x", xs.min(), xs.max())


def gate():
    a = X.remap(X.load("prop_gate"), X.STONE)
    spots = X.remap(a, {"A46336": "8C8579", "BA7949": "9C8F85", "A9663E": "8C8579", "A7693C": "8C8579", "985E41": "6E6A62"})
    door = np.zeros(a.shape[:2], bool); door[370:505, 190:330] = True
    a[~door] = spots[~door]
    reg = np.zeros(a.shape[:2], bool); reg[350:, :] = True
    a = remap1(X.bricks(a, reg, y0=505 % 16), DARK)
    m = cap_mask(a, 6, 2.0, period_x=512, seed=9) | top_cap(a, 4, 1.0, period_x=512, seed=10) | stone_top(a, ymax=340)
    a = paint_snow(a, m, period_x=512, seed=11)
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    # biển 鄴 trên vòm cửa
    bx0, by0, bx1, by1 = 236, 338, 276, 374
    d.rectangle((bx0 - 3, by0 - 3, bx1 + 3, by1 + 3), fill=OUTL)
    d.rectangle((bx0 - 1, by0 - 1, bx1 + 1, by1 + 1), fill=hx("D4A537"))
    d.rectangle((bx0 + 2, by0 + 2, bx1 - 2, by1 - 2), fill=hx("B8322A"))
    t = X.text("鄴", 28, hx("E8C547") + (255,))
    im.alpha_composite(t, ((bx0 + bx1) // 2 - t.width // 2, (by0 + by1) // 2 - t.height // 2))
    d.rectangle((bx0 - 3, by0 - 6, bx1 + 3, by0 - 3), fill=SNOW)                      # tuyết trên mép biển
    d.line((bx0 - 3, by0 - 7, bx1 + 3, by0 - 7), fill=OUTL)
    # 2 cờ dọc đỏ chữ 袁 (phe Viên)
    for cx in (110, 410):
        x0, x1, y0, y1 = cx - 17, cx + 17, 362, 452
        d.rectangle((x0 - 2, y0 - 6, x1 + 2, y0 - 2), fill=hx("6B3A22"), outline=OUTL)
        d.polygon([(x0, y0), (x1, y0), (x1, y1), (cx, y1 - 12), (x0, y1)], fill=hx("B8322A"), outline=OUTL)
        d.line((x0 + 3, y0 + 2, x0 + 3, y1 - 4), fill=hx("D9433A"), width=2)
        d.line((x0 + 1, y0 + 4, x1 - 1, y0 + 4), fill=hx("D4A537"), width=2)
        t = X.text("袁", 26, hx("E8C547") + (255,), OUTL, 2)
        im.alpha_composite(t, (cx - t.width // 2, y0 + 16))
        d.rectangle((x0 - 3, y0 - 10, x1 + 3, y0 - 6), fill=SNOW, outline=OUTL)          # mũ tuyết trên cán cờ
        for ix in (x0 + 4, cx + 2, x1 - 6):                                              # nhũ băng nhỏ dưới cán
            d.polygon([(ix, y0 - 2), (ix + 4, y0 - 2), (ix + 2, y0 + 6)], fill=hx("DCE3EA"), outline=OUTL)
    a = np.asarray(im).copy()
    a[..., :3] = X.snap_to_palette(a[..., :3], a[..., 3], X.PAL)
    a[..., 3] = np.where(a[..., 3] > 0, 255, 0)
    X.save(a, "prop_gate_ye")


if __name__ == "__main__":
    walls()
    gate()
