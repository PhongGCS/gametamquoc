"""
art/gd2/icon_vfx/tools/effects_mon.py — đạn/chiêu quái & boss vùng 1–3 (fx_mon_*), vẽ procedural, 0 credit.

Dùng lại art/vfx/tools/vfx_lib.py + effects.py (chỉ import, không sửa file chung).
Quy ước như art/vfx (notes.md): 1 hàng, 12 fps, game vẽ TÂM Ô tại điểm neo, blend cộng sáng (ADD);
  proj   = đạn, ảnh hướng sang PHẢI, game xoay theo hướng bay;
  ground = tâm ô đặt ở chân điểm đích (ô 128×256 kiểu fx_loi_kich: chân ở y=128, sét từ mép trên xuống);
  body   = tâm ô = chân + (0,-48).
"""
import math
import sys
from pathlib import Path

import numpy as np

ART = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ART / "vfx" / "tools"))
import vfx_lib  # noqa: E402
from effects import TAU, bolt_path, crack_set, draw_arrow, draw_cracks, flame  # noqa: E402
from vfx_lib import ease_out  # noqa: E402

# §6 không có nguyên tố "độc" → ramp tự ghép từ màu §6 có sẵn: viền tím tối Trận pháp #5A2E8F (áo tím hoạn quan),
# chính/lõi xanh Hồi máu #7EE07E / #F0FFE0. Mọi bậc (màu + highlight §5) đều nằm trong bảng.
vfx_lib.ELEMENTS.setdefault("poison", ("F0FFE0", "7EE07E", "5A2E8F"))


# ---------------------------------------------------------------- fx_mon_mui_ten (64×16, proj) — tên cung thủ Khăn Vàng
def fx_mon_mui_ten(i, cv):
    """Tên gỗ thô, màu đất (khác tên xanh gió của Thần Xạ): vệt mờ ngắn phía sau, không quầng."""
    cv.stroke([(4, 8), (26, 8)], [0.3, 1.6], [0.0, 0.28])
    draw_arrow(cv, 8, 60, 8, 1.0, 1.05, glow=False)
    cv.stroke([(10, 8), (50, 8)], 0.55, 0.35)


# ---------------------------------------------------------------- fx_mon_no (64×16, proj) — tên nỏ (Nỏ Thủ Hổ Lao)
def fx_mon_no(i, cv):
    """Tên nỏ: ngắn, thân dày, mũi sắt hình thoi to, đuôi lông ngắn; vệt gió 2 sợi (bay nhanh)."""
    y = 8
    for dy in (-3.2, 3.2):
        cv.stroke([(4, y + dy), (22, y + dy * 0.6)], [0.2, 0.7], [0.0, 0.4])
    cv.stroke([(18, y), (60, y)], 4.0, 0.16)  # quầng mờ
    cv.stroke([(22, y), (50, y)], 1.25, 0.85)  # thân
    cv.poly([(61, y), (49, y - 4.6), (52, y), (49, y + 4.6)], 1.5, blur=0.2)  # mũi
    for s in (-1, 1):
        cv.poly([(20, y), (27, y), (25, y + s * 3.4), (19, y + s * 3.4)], 0.7, blur=0.25)


# ---------------------------------------------------------------- fx_mon_bua_bay (64, proj, lặp 4) — bùa vàng bay
def fx_mon_bua_bay(i, cv):
    """Lá bùa giấy vàng LẬT VÒNG khi bay (bề rộng ~ |cos|), đuôi tàn giấy cháy; khác fx_phu_chu (bùa phẳng, chao)."""
    ph = TAU * i / 4
    cx, cy = 40, 32
    flip = abs(math.cos(ph / 2 + 0.35))      # 0..1, 4 frame = nửa vòng lật → lặp liền
    ang = math.radians(-18 + 10 * math.sin(ph))
    hw, hh = 7.5, 12 * (0.25 + 0.75 * flip)  # giấy dài dọc, lật quanh trục dọc thân bay
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    # đuôi tàn cháy
    cv.stroke([(cx - 6, cy), (6, cy + 2)], [5.0, 1.2], [0.42, 0.0])
    cv.stroke([(cx - 6, cy), (10, cy + 1)], [1.3, 0.4], [0.7, 0.0])
    for j in range(5):
        u = ((j / 5) + i / 4) % 1
        x = cx - 12 - u * 34
        y = cy + 2 + 7 * math.sin(TAU * (u + j * 0.29)) * u
        cv.blob(x, y, 1.3 + 0.6 * (1 - u), 1.0 * (1 - u))
    cv.blob(cx, cy, 14, 0.25)
    cv.poly([tr(-hh, -hw), tr(hh, -hw), tr(hh, hw), tr(-hh, hw)], 0.8, blur=0.4)
    if flip > 0.45:  # mặt có chữ bùa
        k = flip
        cv.stroke([tr(-hh * 0.75, 0), tr(hh * 0.75, 0)], 0.8, 0.8 * k)
        cv.stroke([tr(-hh * 0.4, -4), tr(-hh * 0.4, 4)], 0.7, 0.6 * k)
        cv.stroke([tr(hh * 0.2, -4), tr(hh * 0.45, 0), tr(hh * 0.2, 4)], 0.7, 0.6 * k)
    cv.stroke([tr(-hh, -hw), tr(-hh, hw)], 1.0, 0.45)


# ---------------------------------------------------------------- fx_mon_set (128×256, ground y=128, 8) — sét Trương Giác
def big_bolt(cv, seed, x_top, a, w):
    pts, rng = bolt_path(seed, x_top, 64, 2, 127, depth=6, disp=30)
    cv.stroke(pts, w * 6, a * 0.22)
    cv.stroke(pts, w * 2.4, a * 0.6)
    cv.stroke(pts, w, a * 1.1)
    for b in range(4):
        j = int(rng.integers(8, len(pts) - 16))
        p = pts[j]
        side = rng.choice([-1, 1])
        bp, _ = bolt_path(seed * 5 + b, p[0], p[0] + side * rng.uniform(18, 38), p[1], p[1] + rng.uniform(22, 46), 4, 9)
        s = np.linspace(1, 0.15, len(bp))
        cv.stroke(bp, w * 2.0 * s, a * 0.35 * s)
        cv.stroke(bp, w * 0.6 * s, a * 0.85 * s)


def fx_mon_set(i, cv):
    """Sét gọi từ trời (đánh dọc), mạnh hơn fx_loi_kich: 2 frame tích điện (mây sáng + tia lóe ở đích), 3 frame sét
    kép, rồi vòng chấn + tia lửa tắt dần. Chân đích ở tâm ô (64,128)."""
    G = 128
    cv.blob(64, 6, 46, [0.35, 0.6, 0.8, 0.7, 0.55, 0.35, 0.18, 0.06][i], ry=12)
    if i in (0, 1):  # tích điện: tia lóe nhỏ quanh điểm đích + mầm sét
        rng = np.random.default_rng(300 + i)
        cv.blob(64, G - 2, [8, 12][i], [0.5, 0.8][i], ry=5)
        for _ in range(4 + 2 * i):
            a = rng.uniform(math.pi, TAU)
            r = rng.uniform(10, 18)
            p0 = (64 + math.cos(a) * 4, G + math.sin(a) * 2)
            p1 = (64 + math.cos(a) * r, G + math.sin(a) * r * 0.5)
            cv.stroke([p0, p1], 0.7, 0.9)
        pts, _ = bolt_path(9 + i, 66, 64, 2, [36, 70][i], 5, 10)
        s = np.linspace(1, 0.1, len(pts))
        cv.stroke(pts, 1.2 * s + 0.3, 0.55 * s)
    if i in (2, 3, 4):
        big_bolt(cv, [0, 0, 401, 402, 401][i], [0, 0, 60, 70, 60][i], [0, 0, 1.8, 1.6, 0.8][i], [0, 0, 2.6, 2.4, 1.6][i])
        if i in (2, 3):  # sét phụ mảnh
            big_bolt(cv, [0, 0, 77, 78][i], [0, 0, 44, 86][i], [0, 0, 0.8, 0.6][i], 1.0)
    imp = [0, 0.3, 2.0, 1.6, 1.0, 0.55, 0.25, 0.08][i]
    cv.blob(64, G - 4, 18, imp)
    cv.blob(64, G, 36, imp * 0.35, ry=13)
    if i >= 3:
        cv.ring(64, G, [0, 0, 0, 20, 32, 42, 50, 56][i], 2.8, [0, 0, 0, 1.0, 0.7, 0.4, 0.2, 0.08][i], ry_scale=0.45)
    if i >= 3:
        rng = np.random.default_rng(91)
        t = i - 2
        for k in range(14):
            a = rng.uniform(math.pi, TAU)
            sp = rng.uniform(9, 15)
            x = 64 + math.cos(a) * sp * t
            y = G + math.sin(a) * sp * t * 0.8 + 2.4 * t * t
            if 4 < x < 124 and y < 250:
                cv.stroke([(x, y), (x - math.cos(a) * 5, y - math.sin(a) * 5)], 0.9, max(0, 1.25 - 0.22 * t))


# ---------------------------------------------------------------- fx_mon_doc_binh (64, proj, lặp 4) — bình độc ném
def fx_mon_doc_binh(i, cv):
    """Bình sành nhỏ xoay vòng khi bay, độc rỉ thành đuôi giọt; quầng độc quanh bình."""
    ph = TAU * i / 4
    cx, cy = 38, 32
    ang = ph + 0.4
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    cv.blob(cx, cy, 15, 0.3)
    # thân bình (tròn) + cổ bình hướng theo góc xoay
    cv.disk(cx, cy, 7.0, 0.85, soft=0.8)
    cv.poly([tr(5, -3), tr(12, -2.4), tr(12, 2.4), tr(5, 3)], 0.85, blur=0.3)
    cv.stroke([tr(12.5, -3.2), tr(12.5, 3.2)], 0.9, 0.9)          # miệng
    cv.blob(*tr(-2.5, -2.5), 2.4, 0.6)                             # ánh sáng thân bình
    # đuôi giọt độc
    cv.stroke([(cx - 8, cy), (6, cy + 3)], [4.6, 1.0], [0.4, 0.0])
    for j in range(5):
        u = ((j / 5) + i / 4) % 1
        x = cx - 12 - u * 34
        y = cy + 2 + 3 * u + 4 * math.sin(TAU * (u + j * 0.41))
        cv.blob(x, y, 1.9 * (1 - 0.5 * u), 1.0 * (1 - u))


# ---------------------------------------------------------------- fx_mon_doc (192, ground, 12) — đám độc hoạn quan
def fx_mon_doc(i, cv):
    """Bình vỡ toé (0–2) → đám khí độc lan, bong bóng sủi, khói cuộn lên (3–9) → tan (10–11). Tâm ô = điểm đích."""
    C = 96
    rng = np.random.default_rng(611)
    nz = cv.noise(6, 900 + i)
    L0 = cv.L.copy()
    # toé
    if i <= 3:
        cv.blob(C, C, [9, 16, 12, 6][i], [1.6, 1.8, 0.9, 0.3][i])
        for k in range(10):
            a = TAU * k / 10 + rng.uniform(-0.2, 0.2)
            r0, r1 = [2, 8, 22, 34][i], [16, 34, 46, 52][i]
            cv.stroke([(C + r0 * math.cos(a), C + r0 * math.sin(a) * 0.6), (C + r1 * math.cos(a), C + r1 * math.sin(a) * 0.6)],
                      [2.2, 0.6], [[1.1, 1.2, 0.7, 0.3][i], 0.1])
    # vũng / đám khí (elip phối cảnh)
    R = 18 + 58 * ease_out(min(1, i / 5))
    pool = [0.15, 0.35, 0.5, 0.6, 0.62, 0.62, 0.6, 0.55, 0.48, 0.38, 0.22, 0.08][i]
    cv.disk(C, C + 4, R, pool, soft=9, ry_scale=0.55)
    # cuộn khói
    if i >= 2:
        g = [0, 0, 0.3, 0.6, 0.85, 1.0, 1.0, 0.95, 0.8, 0.6, 0.35, 0.12][i]
        for k in range(9):
            a = rng.uniform(0, TAU)
            rr = rng.uniform(0.15, 0.85) * R
            x = C + rr * math.cos(a)
            y0 = C + 4 + rr * math.sin(a) * 0.55
            lift = (i - 2) * rng.uniform(2.5, 4.5)
            cv.blob(x, y0 - lift, rng.uniform(9, 15) * (0.8 + 0.04 * i), 0.55 * g, ry=rng.uniform(7, 11))
    # bong bóng nổi, vỡ
    if 3 <= i <= 10:
        for k in range(10):
            a = rng.uniform(0, TAU)
            rr = rng.uniform(0.1, 0.8) * R
            t = (i + k * 0.37) % 3 / 3
            x = C + rr * math.cos(a)
            y = C + 4 + rr * math.sin(a) * 0.55 - 10 * t
            cv.ring(x, y, 1.5 + 2.5 * t, 0.7, 0.9 * (1 - t))
            if t < 0.2:
                cv.blob(x, y, 1.6, 0.8)
    add = cv.L - L0
    cv.L = L0 + add * (0.5 + 0.8 * nz)


# ---------------------------------------------------------------- fx_mon_lua_nem (64, proj, lặp 4) — hũ lửa ném
def fx_mon_lua_nem(i, cv):
    """Hũ dầu cháy bay: lõi tròn sáng, lưỡi lửa bốc NGƯỢC hướng bay (về trái), tàn lửa."""
    ph = TAU * i / 4
    cx, cy = 42, 32
    cv.blob(cx, cy, 16, 0.3)
    cv.disk(cx, cy, 6.5, 1.1, soft=1.0)
    for k, (dy, ln, w) in enumerate(((-4, 22, 4.5), (0, 30, 5.5), (4, 20, 4.0))):
        L = ln * (0.85 + 0.15 * math.sin(ph + k * 2.1))
        pts = [(cx - 2 - s * L, cy + dy * (1 + s) + 2.5 * math.sin(ph * 1 + s * 5 + k) * s) for s in np.linspace(0, 1, 10)]
        s = np.linspace(1, 0.1, 10)
        cv.stroke(pts, w * s, 0.9 * s)
    for j in range(5):
        u = ((j / 5) + i / 4) % 1
        x = cx - 16 - u * 32
        y = cy + 6 * math.sin(TAU * (u + j * 0.33)) * u
        cv.blob(x, y, 1.4, 1.0 * (1 - u))


# ---------------------------------------------------------------- fx_mon_lua_no (192, ground, 8) — lửa ném vỡ, cháy vùng
def fx_mon_lua_no(i, cv):
    C = 96
    nz = cv.noise(4, 777 + i)
    L0 = cv.L.copy()
    rng = np.random.default_rng(97)
    cv.disk(C, C, 12 + 54 * ease_out(i / 3), [0.3, 0.32, 0.3, 0.28, 0.25, 0.2, 0.12, 0.05][i], soft=6, ry_scale=0.58)
    cv.blob(C, C - 2, [14, 22, 18, 12, 8, 5, 3, 2][i], [1.8, 1.9, 1.1, 0.7, 0.45, 0.3, 0.15, 0.05][i], ry=[10, 14, 12, 9, 6, 4, 3, 2][i])
    if i <= 3:  # mảnh hũ + dầu toé
        for k in range(9):
            a = rng.uniform(math.pi * 1.05, math.pi * 1.95) if k < 6 else rng.uniform(0, math.pi)
            sp = rng.uniform(12, 18)
            t = i + 0.6
            x = C + math.cos(a) * sp * t
            y = C + math.sin(a) * sp * t * 0.6 + 2.0 * t * t
            cv.blob(x, y, 1.8, 1.2 - 0.25 * i)
    spots = [(rng.uniform(-1, 1) * 54, rng.uniform(-1, 1) * 30) for _ in range(9)]
    gf = [0.4, 0.9, 1.0, 0.95, 0.8, 0.6, 0.38, 0.15][i]
    flame(cv, C, C + 4, [40, 58, 52, 44, 34, 24, 14, 6][i], 11, 1.4 * gf, i * 1.4, 0.3)
    for k, (dx, dy) in enumerate(spots):
        if math.hypot(dx / 54, dy / 30) > ease_out(i / 3) * 1.05:
            continue
        flame(cv, C + dx, C + dy + 2, 26 * gf * (0.7 + 0.3 * math.sin(i * 2.1 + k)), 5.5, 1.0 * gf, i * 1.9 + k, 0.6)
    add = cv.L - L0
    cv.L = L0 + add * (0.55 + 0.75 * nz)


# ---------------------------------------------------------------- fx_mon_trieu_hoi (192, ground, 10) — triệu hồi quỷ binh
def fx_mon_trieu_hoi(i, cv):
    """Đạo sĩ / Trương Giác gọi quỷ binh: vòng bùa vàng trên đất, giấy bùa xoáy lên thành cột sáng rồi bung (frame 6 =
    lúc quỷ binh hiện ra), tàn giấy rơi. Tâm ô = chân điểm triệu hồi."""
    C = 96
    G = 132  # chân hơi thấp hơn tâm để cột sáng có chỗ vươn lên
    ring_a = [0.5, 0.9, 1.0, 1.0, 1.0, 0.9, 0.7, 0.45, 0.22, 0.08][i]
    rr = 34 + 4 * ease_out(i / 3)
    cv.ring(C, G, rr, 2.2, ring_a, ry_scale=0.42)
    cv.ring(C, G, rr - 9, 1.2, ring_a * 0.6, ry_scale=0.42,
            mod=lambda t: 0.5 + 0.5 * np.cos(8 * t + i * 0.6))
    cv.disk(C, G, rr, ring_a * 0.18, soft=6, ry_scale=0.42)
    # giấy bùa xoáy lên
    offs = np.random.default_rng(23).uniform(0, 46, 8)
    for k in range(8):
        a = TAU * k / 8 + i * 0.55
        h = (i * 6 + offs[k]) % 46 if i < 8 else 0
        rad = rr * (1 - h / 70)
        x = C + rad * math.cos(a)
        y = G + rad * math.sin(a) * 0.42 - h
        if i < 8:
            sz = 2.6
            cv.poly([(x - sz, y - sz * 1.5), (x + sz, y - sz * 1.5), (x + sz, y + sz * 1.5), (x - sz, y + sz * 1.5)],
                    0.9 * min(1, ring_a + 0.2), blur=0.4)
    # cột sáng bung
    col = [0, 0, 0.1, 0.25, 0.5, 0.9, 1.4, 0.8, 0.35, 0.1][i]
    if col:
        cv.stroke([(C, G), (C, G - 104)], [16, 4], [col * 0.35, 0.0])
        cv.stroke([(C, G), (C, G - 90)], [5, 1.2], [col, 0.0])
        cv.blob(C, G - 20, 18, col * 0.5, ry=26)
    if i >= 6:  # tàn giấy rơi
        rng = np.random.default_rng(55)
        for k in range(12):
            a = rng.uniform(0, TAU)
            sp = rng.uniform(14, 26)
            t = i - 5
            x = C + math.cos(a) * sp * t * 0.8
            y = G - 50 + math.sin(a) * 10 * t + 3.0 * t * t
            cv.blob(x, y, 1.4, 1.0 - 0.2 * t)


# ---------------------------------------------------------------- fx_mon_gio_cat (256, ground, lặp 8) — gió cát Trương Bảo
def fx_mon_gio_cat(i, cv):
    """Lốc cát xoáy quanh điểm đích (lặp liền, game giữ bao lâu tuỳ chiêu): 3 dải cát elip xoay + hạt cát bay vòng."""
    C = 128
    ph = TAU * i / 8
    for k, (r, w, a0) in enumerate(((44, 7, 0.55), (72, 9, 0.45), (98, 8, 0.32))):
        cv.ring(C, C + 6, r, w, a0, ry_scale=0.5,
                mod=lambda t, k=k: np.clip(np.cos(t - ph * (1 if k % 2 == 0 else -1)), 0, 1) ** 2)
    cv.disk(C, C + 6, 100, 0.16, soft=12, ry_scale=0.5)
    rng = np.random.default_rng(140)
    for k in range(36):
        r = rng.uniform(20, 108)
        a = rng.uniform(0, TAU) + ph * (1 if k % 3 else -1)
        h = rng.uniform(0, 40) * (1 - r / 140)
        x = C + r * math.cos(a)
        y = C + 6 + r * math.sin(a) * 0.5 - h
        tx, ty = -math.sin(a), math.cos(a) * 0.5
        cv.stroke([(x, y), (x - tx * 6, y - ty * 6)], [1.1, 0.4], [0.9, 0.2])
    # bụi cuộn giữa
    cv.blob(C, C - 10, 26, 0.22 + 0.06 * math.sin(ph), ry=34)


# ---------------------------------------------------------------- fx_mon_bua_no (192, ground, 8) — bùa nổ (phù thuỷ phép vùng)
def fx_mon_bua_no(i, cv):
    """Lá bùa rơi xuống điểm đích (0–1), bùng sáng vàng thành vòng + chữ bùa vạch trên đất (2–5), tàn giấy (5–7)."""
    C = 96
    if i <= 1:
        y = [52, 82][i]
        cv.poly([(C - 5, y - 9), (C + 5, y - 9), (C + 5, y + 9), (C - 5, y + 9)], 0.9, blur=0.4)
        cv.stroke([(C, y - 6), (C, y + 6)], 0.7, 0.7)
        cv.blob(C, C, 10 + 6 * i, 0.3 + 0.3 * i, ry=5)
    core = [0, 0, 2.0, 1.4, 0.8, 0.4, 0.15, 0.05][i]
    cv.blob(C, C - 4, [0, 0, 20, 24, 20, 16, 12, 8][i], core, ry=[0, 0, 16, 18, 14, 10, 8, 6][i])
    if i >= 2:
        r = [0, 0, 26, 46, 60, 68, 72, 74][i]
        a = [0, 0, 1.3, 1.0, 0.7, 0.45, 0.22, 0.08][i]
        cv.ring(C, C, r, 3.0, a, ry_scale=0.55)
        cv.ring(C, C, r * 0.62, 1.4, a * 0.7, ry_scale=0.55, mod=lambda t: 0.4 + 0.6 * np.abs(np.cos(4 * t)))
        rng = np.random.default_rng(170)
        for k in range(8):
            ang = TAU * k / 8 + rng.uniform(-0.15, 0.15)
            r0, r1 = r * 0.25, r * 0.95
            cv.stroke([(C + r0 * math.cos(ang), C + r0 * math.sin(ang) * 0.55),
                       (C + r1 * math.cos(ang), C + r1 * math.sin(ang) * 0.55)], [2.2, 0.5], [a * 0.9, 0.1])
    if i >= 4:
        rng = np.random.default_rng(171)
        for k in range(10):
            ang = rng.uniform(math.pi, TAU)
            sp = rng.uniform(9, 15)
            t = i - 3
            x = C + math.cos(ang) * sp * t
            y = C + math.sin(ang) * sp * t * 0.7 + 2.5 * t * t
            cv.poly([(x - 1.6, y - 2.2), (x + 1.6, y - 2.2), (x + 1.6, y + 2.2), (x - 1.6, y + 2.2)], 1.0 - 0.2 * t, blur=0.3)


# ---------------------------------------------------------------- fx_mon_doc_hit (96, body, 4) — trúng độc (rắn cắn)
def fx_mon_doc_hit(i, cv):
    C = 48
    rng = np.random.default_rng(181)
    cv.blob(C, C, [7, 11, 9, 6][i], [1.5, 1.7, 0.7, 0.2][i])
    for k in range(7):
        ang = rng.uniform(0, TAU)
        sp = rng.uniform(9, 14)
        t = i + 0.7
        x = C + math.cos(ang) * sp * t
        y = C + math.sin(ang) * sp * t + 1.6 * t * t
        cv.blob(x, y, 2.4 * (1 - 0.15 * i), 1.2 - 0.25 * i)
    if i >= 1:
        cv.ring(C, C, [0, 13, 22, 29][i], 1.8, [0, 0.9, 0.5, 0.18][i])
        for j in range(3):  # bọt khí độc bốc lên
            cv.ring(C - 12 + 12 * j, C - 6 - 6 * i - 3 * j, 2 + i * 0.6, 0.6, 0.8 - 0.15 * i)


# ---------------------------------------------------------------- fx_mon_khoi (128, ground, 8) — khói ẩn/hiện (thích khách)
def fx_mon_khoi(i, cv):
    """Phụt khói tròn quanh chân (dùng cả khi ẩn thân và khi hiện ra đánh lén); tâm ô = chân, khói cao tới ~y=34."""
    C, G = 64, 92
    nz = cv.noise(4, 1200 + i)
    L0 = cv.L.copy()
    rng = np.random.default_rng(191)
    g = [0.6, 1.0, 1.0, 0.9, 0.7, 0.5, 0.3, 0.12][i]
    sp = ease_out(min(1, (i + 1) / 4))
    for k in range(11):
        ang = TAU * k / 11 + rng.uniform(-0.2, 0.2)
        r = (14 + 30 * sp) * rng.uniform(0.7, 1.0)
        lift = rng.uniform(0, 34) * sp + i * 1.5
        cv.blob(C + r * math.cos(ang), G + r * math.sin(ang) * 0.45 - lift, 9 + 5 * sp, 0.5 * g, ry=8 + 4 * sp)
    cv.blob(C, G - 22, 18 + 8 * sp, 0.45 * g, ry=26)
    add = cv.L - L0
    cv.L = L0 + add * (0.45 + 0.8 * nz)
    if i <= 1:
        cv.blob(C, G - 20, 10, [0.9, 0.4][i], ry=20)


# ---------------------------------------------------------------- fx_mon_dap_dat (192, ground, 8) — Trương Lương đập đất
def fx_mon_dap_dat(i, cv):
    """Đập đất: frame 0 = lúc vũ khí chạm đất (game phát ở frame 4–5 hàng skill). Lóe va chạm, vết nứt toả ra,
    vòng bụi lan (elip phối cảnh), đá vụn văng; tắt dần 5–7. Tâm ô = điểm đập."""
    C = 96
    cv.blob(C, C, [16, 12, 8, 5, 3, 2, 1, 0.5][i], [2.0, 1.3, 0.7, 0.4, 0.2, 0.1, 0.05, 0][i], ry=[9, 7, 5, 3, 2, 2, 1, 1][i])
    cracks = crack_set(511, C, C, 7, 5, 9, 7, ry=0.55)
    draw_cracks(cv, cracks, [0.35, 0.7, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0][i],
                [1.4, 1.5, 1.3, 1.0, 0.75, 0.5, 0.3, 0.12][i], [0.45, 0.5, 0.4, 0.3, 0.2, 0.12, 0.07, 0.03][i])
    if i >= 1:
        r = [0, 26, 44, 58, 68, 75, 80, 83][i]
        a = [0, 1.1, 0.95, 0.75, 0.55, 0.35, 0.2, 0.08][i]
        cv.ring(C, C, r, 4.0, a, ry_scale=0.5)
        cv.disk(C, C, r, a * 0.18, soft=8, ry_scale=0.5)
        rng = np.random.default_rng(521)
        for k in range(14):  # cụm bụi trên vòng
            ang = rng.uniform(0, TAU)
            rr = r * rng.uniform(0.85, 1.05)
            cv.blob(C + rr * math.cos(ang), C + rr * math.sin(ang) * 0.5 - (i * 1.2), 6 + i, a * 0.45, ry=4 + i * 0.7)
    if i <= 5:  # đá vụn văng
        rng = np.random.default_rng(531)
        for k in range(12):
            ang = rng.uniform(math.pi * 1.1, math.pi * 1.9)
            sp = rng.uniform(8, 13)
            t = i + 0.5
            x = C + math.cos(ang) * sp * t
            y = C + math.sin(ang) * sp * t * 0.9 + 2.4 * t * t
            cv.blob(x, y, 1.8, 1.3 - 0.2 * i)


# ---------------------------------------------------------------- fx_mon_phi_tieu (64×16, proj) — phi đao thích khách
def fx_mon_phi_tieu(i, cv):
    """Phi đao: lưỡi lá liễu ngắn, chuôi vòng nhỏ + tua; vệt gió mảnh (nhanh, gọn — khác tên nỏ)."""
    y = 8
    cv.stroke([(4, y), (30, y)], [0.2, 1.0], [0.0, 0.35])
    cv.stroke([(26, y), (60, y)], 3.4, 0.15)
    cv.poly([(61, y), (50, y - 3.4), (36, y - 1.8), (36, y + 1.8), (50, y + 3.4)], 1.35, blur=0.2)  # lưỡi
    cv.stroke([(38, y), (58, y)], 0.45, 0.5)  # sống lưỡi sáng
    cv.stroke([(35, y - 3.6), (35, y + 3.6)], 1.0, 1.0)  # chắn tay
    cv.stroke([(26, y), (34, y)], 1.3, 0.75)  # chuôi
    cv.ring(23.5, y, 2.2, 0.7, 0.9)  # vòng đuôi
    cv.stroke([(21, y), (14, y - 2.5), (9, y - 1)], [0.9, 0.3, 0.2], [0.6, 0.3, 0.0])  # tua


# name: (fn, cell_w, cell_h, frames, element, anchor, loop, extra)
EFFECTS = {
    "fx_mon_mui_ten": (fx_mon_mui_ten, 64, 16, 1, "earth", "proj", True, {"edge": 1.5}),
    "fx_mon_no": (fx_mon_no, 64, 16, 1, "phys", "proj", True, {"edge": 1.5}),
    "fx_mon_bua_bay": (fx_mon_bua_bay, 64, 64, 4, "buff", "proj", True, {"edge": 3}),
    "fx_mon_set": (fx_mon_set, 128, 256, 8, "lightning", "ground", False, {"top": 10}),
    "fx_mon_doc_binh": (fx_mon_doc_binh, 64, 64, 4, "poison", "proj", True, {"edge": 3}),
    "fx_mon_doc": (fx_mon_doc, 192, 192, 12, "poison", "ground", False, {}),
    "fx_mon_lua_nem": (fx_mon_lua_nem, 64, 64, 4, "fire", "proj", True, {"edge": 3}),
    "fx_mon_lua_no": (fx_mon_lua_no, 192, 192, 8, "fire", "ground", False, {}),
    "fx_mon_trieu_hoi": (fx_mon_trieu_hoi, 192, 192, 10, "buff", "ground", False, {}),
    "fx_mon_gio_cat": (fx_mon_gio_cat, 256, 256, 8, "earth", "ground", True, {}),
    "fx_mon_bua_no": (fx_mon_bua_no, 192, 192, 8, "buff", "ground", False, {}),
    "fx_mon_doc_hit": (fx_mon_doc_hit, 96, 96, 4, "poison", "body", False, {}),
    "fx_mon_khoi": (fx_mon_khoi, 128, 128, 8, "phys", "ground", False, {}),
    "fx_mon_dap_dat": (fx_mon_dap_dat, 192, 192, 8, "earth", "ground", False, {}),
    "fx_mon_phi_tieu": (fx_mon_phi_tieu, 64, 16, 1, "phys", "proj", True, {"edge": 1.5}),
}
