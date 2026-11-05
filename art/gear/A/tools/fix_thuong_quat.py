"""
gear/A/tools/fix_thuong_quat.py — sửa theo AD (2026-11-05), 0 credit, vẽ thuật toán trên ảnh rgba gốc của nhánh A.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/A/tools/fix_thuong_quat.py

1. Thương P1–P4: xoá lưỡi cũ (cong một bên như đao) phía trên cổ mũi, GIỮ cổ mũi / đế / cán / chuôi, vẽ lưỡi LÁ
   ĐỐI XỨNG qua trục cán (nhọn thẳng, rộng nhất ~1/3 từ chân lưỡi, nửa trái sáng / nửa phải tối, gân giữa, viền
   #2A1A12, 4x supersample) + tua đỏ ở cổ mũi (P3 giữ tua có sẵn). Khung ảnh giữ nguyên (đỉnh mũi = hàng 0) ->
   export() của weapon_a.py ra đúng tỉ lệ, ô, grip_px như cũ.
2. Quạt P2–P4: P2 cán gỗ đỏ; P3 cán đen + viền sắt quanh khung lông; P4 cán đồng + ngọc lam ở chuôi, lông ánh lam.
Bản cũ: gear/A/work/before_fix/.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from weapon_a import export  # noqa: E402

GA = HERE.parent                                   # art/gear/A
RGBA = GA / "work/rgba"
OUT = GA / "sprites"
LINE = (0x2A, 0x1A, 0x12)


def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# cổ mũi: y_c = đỉnh đế/cổ mũi (dưới đó là cổ, giữ); y_end = đáy cánh lưỡi cũ (dưới đó giữ nguyên hết)
SPEAR = {
    "p1": {"y_c": 225, "y_end": 252, "light": "#8C8579", "dark": "#6E6A62", "hi": "#B7AFA0", "ridge": "#5E6670",
           "tassel": True},
    "p2": {"y_c": 210, "y_end": 244, "light": "#9AA3AD", "dark": "#5E6670", "hi": "#BDC3CA", "ridge": "#465054",
           "tassel": True, "ring": "#C9873A"},
    "p3": {"y_c": 262, "y_end": 262, "light": "#9AA3AD", "dark": "#5E6670", "hi": "#DCE3EA", "ridge": "#465054",
           "tassel": False},
    "p4": {"y_c": 262, "y_end": 282, "light": "#DCE3EA", "dark": "#BDC3CA", "hi": "#E8EDF1", "ridge": "#9AA3AD",
           "tassel": True, "ring": "#C9873A"},
}


def hsv(rgb):
    r = rgb.astype(float) / 255
    mx, mn = r.max(-1), r.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    return mx * 255, sat


def shaft_axis(a, y0, y1):
    xs = [np.nonzero(a[y] > 127)[0] for y in range(y0, y1)]
    return float(np.mean([(x.min() + x.max()) / 2 for x in xs if len(x)]))


def clean_magenta(im):
    r, g, b = (im[..., i].astype(int) for i in range(3))
    m = (r > 140) & (b > 140) & (g < 110) & (im[..., 3] > 0)
    im[m, 3] = 0
    return int(m.sum())


def draw_blade(W, cx, y_bb, w, neck, c, ring=None):
    """lưỡi lá đối xứng, đỉnh ở hàng 0; trả RGBA (H = y_bb + 1)."""
    K = 4
    H = y_bb + 1
    y_w = y_bb - 0.33 * y_bb
    ys = np.linspace(0, y_bb, 160)
    u = np.clip((ys - y_w) / (y_bb - y_w), 0, 1)
    hw = np.where(ys <= y_w, w * (ys / y_w) ** 0.78, w * (1 - u ** 1.6) + neck * u ** 1.6)
    left = [((cx - h) * K, y * K) for y, h in zip(ys, hw)]
    right = [((cx + h) * K, y * K) for y, h in zip(ys, hw)]
    poly = [(cx * K, -3 * K)] + left + right[::-1]          # mũi nhọn chạm hàng 0 (giữ khung như bản cũ)
    big = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    ol = 6 * K
    d.polygon(poly, fill=LINE + (255,))
    # thân lưỡi co vào trong viền: vẽ lại đa giác thu hẹp
    inset = [((cx - max(h - 6, 0)) * K, (y + 6 * (1 - y / y_bb) + 2) * K) for y, h in zip(ys, hw)]
    inset_r = [((cx + max(h - 6, 0)) * K, (y + 6 * (1 - y / y_bb) + 2) * K) for y, h in zip(ys, hw)]
    d.polygon(inset + inset_r[::-1], fill=hx(c["dark"]) + (255,))
    # nửa trái sáng
    d.polygon(inset + [(cx * K, inset[-1][1]), (cx * K, inset[0][1])], fill=hx(c["light"]) + (255,))
    # mép sáng bên trái (vát), gân giữa
    hl = [((cx - max(h - 11, 0)) * K, (y + 8) * K) for y, h in zip(ys, hw) if h > 14 and y < y_bb - 18]
    if len(hl) > 2:
        d.line(hl, fill=hx(c["hi"]) + (255,), width=3 * K, joint="curve")
    d.line([(cx * K, 14 * K), (cx * K, (y_bb - 4) * K)], fill=hx(c["ridge"]) + (255,), width=2 * K)
    d.line([((cx - 2.5) * K, 18 * K), ((cx - 2.5) * K, (y_bb - 8) * K)], fill=hx(c["hi"]) + (255,), width=K + 1)
    if ring:                                     # vòng đồng ở chân lưỡi
        yr0, yr1 = y_bb - 16, y_bb - 6
        hr = float(np.interp(yr0, ys, hw)) + 2
        d.rectangle([(cx - hr) * K, yr0 * K, (cx + hr) * K, yr1 * K], fill=hx(ring) + (255,), outline=LINE + (255,),
                    width=ol // 2)
        d.line([((cx - hr + 3) * K, (yr0 + 3) * K), ((cx + hr - 3) * K, (yr0 + 3) * K)], fill=(0xE0, 0xB2, 0x3A, 255),
               width=K)
    return np.asarray(big.resize((W, H), Image.LANCZOS))


def draw_tassel(W, H, cx, y0, spread):
    K = 4
    big = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    red, dk = hx("#B8322A"), hx("#8E3B32")
    strands = []
    for i in range(-4, 5):
        x_end = cx + i * spread / 4.2
        y_end = y0 + 46 + (4 - abs(i)) * 5
        mid = (cx + i * spread / 9, y0 + 18)
        strands.append(([(cx * K, y0 * K), (mid[0] * K, mid[1] * K), (x_end * K, y_end * K)], i))
    for pts, _ in strands:                        # viền ngoài
        d.line(pts, fill=LINE + (255,), width=11 * K, joint="curve")
    for pts, i in strands:
        d.line(pts, fill=(dk if i % 2 else red) + (255,), width=6 * K, joint="curve")
    d.ellipse([(cx - 11) * K, (y0 - 7) * K, (cx + 11) * K, (y0 + 9) * K], fill=red + (255,), outline=LINE + (255,),
              width=4 * K)
    d.line([((cx - 6) * K, (y0 - 2) * K), ((cx + 1) * K, (y0 - 4) * K)], fill=hx("#D9433A") + (255,), width=2 * K)
    return np.asarray(big.resize((W, H), Image.LANCZOS))


def over(dst, src):
    a = Image.fromarray(dst)
    a.alpha_composite(Image.fromarray(src))
    return np.asarray(a).copy()


def fix_spear(tier, c):
    im = np.asarray(Image.open(GA / f"work/before_fix/rgba/weapon_thuong_{tier}.png").convert("RGBA")).copy()
    H, W = im.shape[:2]
    mag = clean_magenta(im)
    a = im[..., 3]
    y_c, y_end = c["y_c"], c["y_end"]
    cx = shaft_axis(a, y_end + 70, y_end + 140)
    v, sat = hsv(im[..., :3])
    steel = (sat < 0.25) & (v >= 100) & (a > 0)
    dark = (v < 75) & (a > 0)
    # độ rộng lưỡi cũ (để lưỡi mới cỡ tương đương), trước khi xoá
    old_w = max((np.ptp(np.nonzero(steel[y])[0]) + 1) if steel[y].any() else 0 for y in range(0, y_end))
    keep = np.ones((H, W), bool)
    keep[:y_c] = False
    if y_end > y_c:
        band = np.zeros((H, W), bool)
        band[y_c:y_end + 40] = True
        core = band & (a > 0) & ~steel & ~dark
        lab, n = ndimage.label(core)
        seed = lab[y_end + 25, int(round(cx))]
        comp = lab == seed if seed else np.zeros_like(core)
        near = ndimage.distance_transform_edt(~comp) <= 8
        rows = np.zeros((H, W), bool)
        rows[y_c:y_end + 1] = True
        keep &= ~rows | comp | (dark & near)
    kept = im.copy()
    kept[~keep, 3] = 0
    y_bb = y_c + 12
    w = min(0.42 * old_w, cx - 5, W - cx - 5)
    neck = 9
    blade = np.zeros_like(im)
    b = draw_blade(W, cx, y_bb, w, neck, c, c.get("ring"))
    blade[:b.shape[0]] = b
    new = over(blade, kept)                       # cổ mũi / đế vẽ ĐÈ chân lưỡi
    if c["tassel"]:
        spread = min(cx - 7, W - cx - 7, 34)
        new = over(new, draw_tassel(W, H, cx, y_bb - 2, spread))
    # đỉnh mũi phải ở hàng 0 như bản cũ (giữ tỉ lệ khi export): chấm viền 3 px đầu mũi
    xc = int(round(cx))
    new[0:2, xc - 1:xc + 2] = (*LINE, 255)
    ys = np.nonzero(new[..., 3].max(1) > 127)[0]
    assert ys.min() == 0 and ys.max() == np.nonzero(im[..., 3].max(1) > 127)[0].max(), (tier, ys.min(), ys.max())
    same_below = np.array_equal(new[y_bb + 70:], im[y_bb + 70:])
    Image.fromarray(new).save(RGBA / f"weapon_thuong_{tier}.png")
    print(f"thuong_{tier}: trục x {cx:.1f}, lưỡi rộng {2 * w:.0f}px (cũ {old_w}), chân lưỡi y {y_bb}, "
          f"xoá viền tím {mag}px, cán từ y {y_bb + 70} trở xuống giữ nguyên: {same_below}")
    export(new, "thuong", tier, OUT)


def ramp(t, cols):
    t = np.clip(t, 0, 1)
    cs = np.array([hx(c) for c in cols], float)
    xs = np.linspace(0, 1, len(cs))
    return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1)


def lum(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def fix_fan(tier):
    im = np.asarray(Image.open(GA / f"work/before_fix/rgba/weapon_quat_{tier}.png").convert("RGBA")).copy()
    H, W = im.shape[:2]
    mag = clean_magenta(im)
    rgb = im[..., :3].astype(float)
    a = im[..., 3] > 0
    v, sat = hsv(im[..., :3])
    L = lum(rgb)
    r, g, bl = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    feather = a & (v > 150) & (sat < 0.22)
    lab, n = ndimage.label(feather)
    sizes = ndimage.sum(feather, lab, range(1, n + 1))
    feather = np.isin(lab, 1 + np.nonzero(sizes > 300)[0])
    fy = np.nonzero(feather.any(1))[0]
    head = ndimage.binary_fill_holes(ndimage.binary_closing(feather, iterations=6))
    y_head = fy.max()                              # đáy khối lông
    yy = np.arange(H)[:, None].repeat(W, 1)
    warm = a & ~feather & (sat > 0.28) & (r > g) & (r > bl) & (v > 60)          # gỗ / da / đồng
    blue = a & (bl > r + 25) & (bl > 90)                                          # dây / ngọc lam
    out = rgb.copy()
    note = ""
    if tier == "p2":                               # cán gỗ ĐỎ
        m = warm & ~blue
        t = (L[m] - 40) / 140
        out[m] = ramp(t, ["#5C3024", "#8E3B32", "#B8322A", "#D9433A"])
        note = f"cán đỏ {m.sum()}px"
    elif tier == "p3":                             # cán đen + viền sắt quanh khung lông
        m = a & ~feather & (yy > y_head - 30) & ~(dark_mask := (v < 60)) & ~((r > 120) & (r > 1.6 * g))
        t = (L[m] - 20) / 120
        out[m] = ramp(t, ["#2B2A30", "#2B2A30", "#4A5A78"])
        # viền sắt: dải 20px trong mép khối lông (phía ngoài), nét trong #5E6670
        dist = ndimage.distance_transform_edt(head)
        rim = head & (dist <= 20) & feather
        inner = head & (dist > 20) & (dist <= 25) & feather
        tr = (L[rim] - 150) / 105
        out[rim] = ramp(tr, ["#5E6670", "#9AA3AD", "#BDC3CA"])
        out[inner] = np.array(hx("#465054"), float)
        note = f"cán đen {m.sum()}px, viền sắt {rim.sum()}px"
    elif tier == "p4":                             # cán ĐỒNG + ngọc lam + lông ánh lam
        m = warm & ~blue & (yy > y_head - 60)
        t = (L[m] - 50) / 150
        out[m] = ramp(t, ["#7E4523", "#A87B2E", "#C9873A", "#E0B23A"])
        gem = blue
        tg = (L[gem] - 40) / 160
        out[gem] = ramp(tg, ["#1F4E5F", "#2A8FA8", "#4FA3C7", "#8FD3FF"])
        tf = (L[feather] - 150) / 105
        out[feather] = ramp(tf, ["#8FD0E6", "#B6E0EF", "#E8FFFF"])
        note = f"cán đồng {m.sum()}px, ngọc lam {gem.sum()}px, lông lam {feather.sum()}px"
    new = im.copy()
    new[..., :3] = out.round().clip(0, 255).astype(np.uint8)
    Image.fromarray(new).save(RGBA / f"weapon_quat_{tier}.png")
    print(f"quat_{tier}: {note}, xoá viền tím {mag}px")
    export(new, "quat", tier, OUT)


def main():
    for tier, c in SPEAR.items():
        fix_spear(tier, c)
    for tier in ("p2", "p3", "p4"):
        fix_fan(tier)


if __name__ == "__main__":
    main()
