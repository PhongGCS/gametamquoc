"""
art/gd2/icon_vfx_b/tools/fx_v4.py — fx quái vùng 4 (0 credit, vẽ bằng script).

  cd server-hero-tam-quoc && uv run --python 3.12 --with pillow --with numpy --with scipy \
      python art/gd2/icon_vfx_b/tools/fx_v4.py

- fx_mon_lao_moc   96×24 ×4, đạn (ảnh hướng PHẢI): lao móc thủy tặc sông Hoài — vật thể đặc (gỗ + sắt + dây thừng),
                   vẽ polygon @8x → @2x → viền ngoài #2A1A12 2 px@2x → ép §6 → 1x. Dây thừng sóng chạy (lặp 4).
- fx_mon_kim_phu_no 192 ×12, chân đích: phép nổ vùng phương sĩ Viên Thuật — ấn tròn vàng kim vẽ trên đất (0–3),
                   lóe (4), cột lửa vàng-đỏ + vòng chấn (5–8), tàn (9–11). Trường sáng vfx_lib, ramp "kimdo"
                   (lõi #FFF6C8 · chính #FFD34D · viền #B8321A), cộng VIỀN TỐI #2A1A12 1 px quanh mảng sáng (AD).
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
NV = HERE.parent
ART = NV.parents[1]
sys.path.insert(0, str(ART / "vfx" / "tools"))
sys.path.insert(0, str(ART / "tools"))
import vfx_lib  # noqa: E402
from vfx_lib import Canvas, downsample, ease_out, render  # noqa: E402
from effects import TAU, flame  # noqa: E402
from process_sprite import add_outer_outline, finish_cell  # noqa: E402

OUT = NV / "sprites"
OL = (0x2A, 0x1A, 0x12)
vfx_lib.ELEMENTS["kimdo"] = ("FFF6C8", "FFD34D", "B8321A")


def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


# ============================================================ lao móc
WOOD, WOOD_L, WOOD_D = hx("8A5A34"), hx("A0703A"), hx("6B3A22")
STEEL, STEEL_D, STEEL_L = hx("9AA3AD"), hx("5E6670"), hx("DCE3EA")
ROPE, ROPE_D = hx("B9A27E"), hx("7A5230")


def lao_moc_frame(i, W=96, H=24, S=8):
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = H / 2

    def P(pts):
        return [(x * S, y * S) for x, y in pts]

    # dây thừng: buộc ở đuôi cán (x=30), kéo về trái thành sóng chạy
    xs = np.linspace(30, 5, 40)
    u = (30 - xs) / 25
    ph = TAU * i / 4
    ys = cy + 0.4 + 3.4 * u ** 1.2 * np.sin(u * 2.4 * math.pi + ph)
    rope = list(zip(xs, ys))
    d.line(P(rope), fill=ROPE, width=int(2.4 * S), joint="curve")
    for k in range(1, len(rope) - 1, 3):  # vằn xoắn sợi thừng
        x, y = rope[k]
        d.line(P([(x - 0.5, y - 1.0), (x + 0.6, y + 1.0)]), fill=ROPE_D, width=int(0.7 * S))
    x, y = rope[-1]  # đầu dây tưa
    for dy in (-1.2, 0, 1.2):
        d.line(P([(x, y), (x - 2.2, y + dy)]), fill=ROPE, width=int(0.9 * S))
    # cán gỗ
    d.polygon(P([(28, cy - 1.8), (70, cy - 1.8), (70, cy + 1.8), (28, cy + 1.8)]), fill=WOOD)
    d.polygon(P([(28, cy - 1.8), (70, cy - 1.8), (70, cy - 0.6), (28, cy - 0.6)]), fill=WOOD_L)
    d.polygon(P([(28, cy + 0.9), (70, cy + 0.9), (70, cy + 1.8), (28, cy + 1.8)]), fill=WOOD_D)
    # quấn thừng ở đuôi cán
    for x0 in (29.5, 32, 34.5):
        d.polygon(P([(x0, cy - 2.4), (x0 + 1.6, cy - 2.4), (x0 + 1.0, cy + 2.4), (x0 - 0.6, cy + 2.4)]), fill=ROPE)
        d.line(P([(x0 + 1.6, cy - 2.4), (x0 + 1.0, cy + 2.4)]), fill=ROPE_D, width=int(0.5 * S))
    # khâu sắt
    d.polygon(P([(68, cy - 2.6), (74, cy - 2.2), (74, cy + 2.2), (68, cy + 2.6)]), fill=STEEL_D)
    d.line(P([(68.5, cy - 1.6), (73.5, cy - 1.4)]), fill=STEEL, width=int(0.9 * S))
    # mũi lao + 2 ngạnh móc ngược (đọc ra "móc")
    tip = [(74, cy - 2.2), (82, cy - 2.6), (92, cy), (82, cy + 2.6), (74, cy + 2.2)]
    d.polygon(P(tip), fill=STEEL)
    d.polygon(P([(74, cy - 2.2), (82, cy - 2.6), (92, cy), (76, cy - 0.4)]), fill=STEEL_L)
    for s in (-1, 1):
        barb = [(80, cy + s * 2.0), (84, cy + s * 2.4), (78, cy + s * 7.8), (75.5, cy + s * 8.6),
                (76.6, cy + s * 6.6), (79.4, cy + s * 4.0)]
        d.polygon(P(barb), fill=STEEL if s < 0 else STEEL_D)
        d.line(P([(83, cy + s * 2.4), (77, cy + s * 8.0)]), fill=STEEL_L if s < 0 else STEEL, width=int(0.6 * S))
    d.line(P([(76, cy + 0.6), (90, cy + 0.2)]), fill=STEEL_D, width=int(0.5 * S))
    return np.asarray(im.resize((W * 2, H * 2), Image.LANCZOS)).copy()


def build_lao_moc(n=4, W=96, H=24):
    f2, f1 = [], []
    for i in range(n):
        c2 = add_outer_outline(lao_moc_frame(i, W, H), 2)
        a, b = finish_cell(c2, (W, H))
        f2.append(a)
        f1.append(b)
    return np.concatenate(f1, 1), np.concatenate(f2, 1)


# ============================================================ kim phù nổ
def seal(cv, C, R, a, rot, prog=1.0):
    """Ấn tròn phương sĩ trên đất (elip phối cảnh 0.5): 2 vòng, bát quái 2 hình vuông xoay, 8 nét phù."""
    ry = 0.5
    n = 64
    k = max(2, int(n * prog))
    ring = [(C + R * math.cos(TAU * t / n - math.pi / 2), C + R * ry * math.sin(TAU * t / n - math.pi / 2)) for t in range(k + 1)]
    cv.stroke(ring, 1.6, a)
    if prog >= 1:
        cv.ring(C, C, R * 0.78, 1.2, a * 0.8, ry_scale=ry)
    if prog > 0.5:
        q = (prog - 0.5) * 2
        for off in (0, math.pi / 4):
            pts = [(C + R * 0.74 * math.cos(rot + off + TAU * j / 4), C + R * 0.74 * ry * math.sin(rot + off + TAU * j / 4))
                   for j in range(5)]
            cv.stroke(pts, 1.1, a * 0.75 * q)
        for j in range(8):  # nét phù (gạch ngắn giữa 2 vòng)
            t = rot * 0.5 + TAU * j / 8
            p0 = (C + R * 0.82 * math.cos(t), C + R * 0.82 * ry * math.sin(t))
            p1 = (C + R * 0.96 * math.cos(t + 0.08), C + R * 0.96 * ry * math.sin(t + 0.08))
            cv.stroke([p0, p1], 1.3, a * q)
        cv.blob(C, C, R * 0.22, a * 0.5 * q, ry=R * 0.11)


def fx_mon_kim_phu_no(i, cv):
    C = 96
    R = 64
    rng = np.random.default_rng(424)
    nz = cv.noise(5, 4400 + i)
    rot = 0.25 * i
    # 0–3 ấn hiện dần, 4–8 còn sáng dưới lửa, 9–11 tắt
    sa = [0.7, 0.9, 1.0, 1.15, 1.6, 1.0, 0.8, 0.6, 0.45, 0.3, 0.16, 0.06][i]
    seal(cv, C, R, sa, rot, prog=min(1.0, (i + 1) / 3))
    if i == 3:  # tích lực: tia sáng hội tụ
        for j in range(8):
            t = TAU * j / 8 + 0.2
            cv.stroke([(C + R * math.cos(t), C + R * 0.5 * math.sin(t)), (C + 12 * math.cos(t), C + 6 * math.sin(t))],
                      [0.6, 1.4], [0.2, 1.0])
        cv.blob(C, C, 10, 1.2, ry=6)
    if i == 4:  # lóe
        cv.blob(C, C - 4, 26, 2.4, ry=16)
        cv.stroke([(C, C), (C, C - 70)], [7, 2], [1.6, 0.2])
    L0 = cv.L.copy()
    if 4 <= i <= 10:  # cột lửa vàng-đỏ: lõi giữa + 8 lưỡi quanh vòng ấn
        g = [0, 0, 0, 0, 0.7, 1.3, 1.2, 1.0, 0.75, 0.45, 0.2][i]
        hc = [0, 0, 0, 0, 40, 74, 80, 70, 56, 40, 24][i]
        flame(cv, C, C + 6, hc, 15, 1.5 * g, i * 1.3, 0.35)
        for j in range(8):
            t = TAU * j / 8 + 0.4
            rr = R * (0.55 + 0.25 * ((j * 3) % 4) / 3)
            x, y = C + rr * math.cos(t), C + rr * 0.5 * math.sin(t) + 4
            h = hc * (0.45 + 0.2 * rng.uniform()) * (1.0 if i >= 5 else 0.6)
            flame(cv, x, y, h, 6.5, 1.1 * g, i * 1.7 + j, 0.6)
    if 5 <= i <= 9:  # vòng chấn trên đất
        t = (i - 5) / 4
        cv.ring(C, C + 2, R * (0.9 + 0.5 * ease_out(t)), 3.2 - 1.6 * t, 1.3 * (1 - t) + 0.1, ry_scale=0.5)
    if i >= 6:  # tàn vàng bay lên
        for k in range(16):
            a0 = rng.uniform(0, TAU)
            r0 = rng.uniform(0.1, 0.9) * R
            tt = i - 5
            x = C + r0 * math.cos(a0) + 2 * math.sin(tt + k)
            y = C + r0 * 0.5 * math.sin(a0) - tt * rng.uniform(5, 9)
            if y > 8:
                cv.blob(x, y, 1.6, max(0, 1.4 - 0.15 * tt))
    add = cv.L - L0
    cv.L = (L0 + add * (0.55 + 0.75 * nz)) * 0.62  # bớt lõi trắng: để vàng #FFD34D + đỏ #B8321A làm chủ


def dark_rim(img, w, n, thr=175, rim_a=215):
    """Viền tối 1 px #2A1A12 quanh mảng sáng chính (alpha ≥ thr), chỉ phủ lên chỗ đang mờ hơn (quầng ngoài)."""
    out = img.copy()
    for f in range(n):
        c = out[:, f * w:(f + 1) * w]
        solid = c[..., 3] >= thr
        lab, k = ndimage.label(solid)
        if k:
            sz = ndimage.sum(solid, lab, range(1, k + 1))
            solid = np.isin(lab, [j + 1 for j, v in enumerate(sz) if v >= 8])
        rim = ndimage.binary_dilation(solid, structure=np.ones((3, 3), bool)) & ~solid
        put = rim & (c[..., 3] < rim_a)
        c[put, :3] = OL
        c[put, 3] = rim_a
    return out


def build_kim_phu_no(n=12, cw=192):
    Ls = []
    for i in range(n):
        cv = Canvas(cw, cw, 2)
        fx_mon_kim_phu_no(i, cv)
        cv.edge_fade(6.0)
        Ls.append(cv.L)
    img1 = render([downsample(l) for l in Ls], "kimdo")
    img2 = render(Ls, "kimdo")
    return dark_rim(img1, cw, n), img2


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    one, two = build_lao_moc()
    Image.fromarray(one, "RGBA").save(OUT / "fx_mon_lao_moc.png", optimize=True)
    Image.fromarray(two, "RGBA").save(OUT / "fx_mon_lao_moc@2x.png", optimize=True)
    one, two = build_kim_phu_no()
    Image.fromarray(one, "RGBA").save(OUT / "fx_mon_kim_phu_no.png", optimize=True)
    Image.fromarray(two, "RGBA").save(OUT / "fx_mon_kim_phu_no@2x.png", optimize=True)
    print("ok")


if __name__ == "__main__":
    main()
