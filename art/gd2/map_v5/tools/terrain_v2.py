"""
gd2/map_v2/work/terrain_v2.py — 5 texture nền vùng 2 vẽ bằng thuật toán (0 credit), liền mép tuyệt đối:
mọi trường nhiễu là nhiễu tuần hoàn (lọc FFT trên lưới quấn vòng), mọi hình vẽ quấn 9 bản dời.
Vẽ ở 1024 (2x) -> thu 512 Lanczos -> ép bảng màu §6 (process_sprite.palette_from_style_guide).

  uv run --python 3.12 --with pillow --with numpy --with scipy python work/terrain_v2.py <out_dir>
"""
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ART = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide, snap_to_palette  # noqa: E402
from proc_terrain import hexrgb, light, shade  # noqa: E402

N, S = 512, 1024


def pnoise(seed, scale, size=S):
    """Nhiễu tuần hoàn: lọc thông thấp nhiễu trắng trong miền tần số. scale = bước sóng (px)."""
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((size, size))
    fx = np.fft.fftfreq(size)[None, :]
    fy = np.fft.fftfreq(size)[:, None]
    f = np.sqrt(fx ** 2 + fy ** 2)
    k = np.exp(-(f * scale) ** 2 * 4)
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * k))
    out = (out - out.mean()) / (out.std() + 1e-9)
    return out


def fbm(seed, scale):
    return pnoise(seed, scale) * 0.65 + pnoise(seed + 1, scale / 2.5) * 0.35


def layer(img, mask, col):
    img[mask] = col


def wrap(draw, fn):
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            fn(draw, dx, dy)


def speckle(im, rnd, n, cols, rmin, rmax):
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        r = rnd.uniform(rmin, rmax)
        c = rnd.choice(cols)
        hi = light(c, 0.3)
        sh = shade(c, 0.7)

        def f(d, dx, dy, x=x, y=y, r=r, c=c, hi=hi, sh=sh):
            d.ellipse((x + dx - r, y + dy - r * 0.75, x + dx + r, y + dy + r * 0.75), fill=sh)
            d.ellipse((x + dx - r * 0.85, y + dy - r * 0.8, x + dx + r * 0.7, y + dy + r * 0.45), fill=c)
            d.ellipse((x + dx - r * 0.55, y + dy - r * 0.6, x + dx, y + dy - r * 0.1), fill=hi)
        wrap(d, f)


def tufts(im, rnd, n, cols, h):
    """Bụi cỏ / gốc rạ nhỏ: chùm 3–5 nét chĩa lên."""
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        c = rnd.choice(cols)
        sh = shade(c, 0.7)
        k = rnd.randint(3, 5)
        hh = h * rnd.uniform(0.7, 1.2)
        blades = [(rnd.uniform(-0.6, 0.6), rnd.uniform(0.7, 1.0)) for _ in range(k)]

        def f(d, dx, dy, x=x, y=y, c=c, sh=sh, blades=blades, hh=hh):
            for a, l in blades:
                d.line((x + dx, y + dy, x + dx + a * hh, y + dy - l * hh), fill=sh, width=5)
            for a, l in blades:
                d.line((x + dx, y + dy, x + dx + a * hh * 0.95, y + dy - l * hh * 0.95), fill=c, width=3)
        wrap(d, f)


def finish(arr_or_im, pal):
    im = arr_or_im if isinstance(arr_or_im, Image.Image) else Image.fromarray(arr_or_im.astype(np.uint8))
    # thu 2x bằng trung bình khối 2×2 (không kẹp mép như Lanczos -> giữ liền mép tuyệt đối)
    a = np.asarray(im.convert("RGB")).astype(float).reshape(N, 2, N, 2, 3).mean((1, 3)).round().astype(np.uint8)
    return snap_to_palette(a, np.full(a.shape[:2], 255), pal)


def tones(base, patches, seed, scale=130):
    """Nền 1 màu + các mảng nhỏ màu gần (cùng bảng §6), mỗi mảng ~10–15 % diện tích, mép mềm kiểu GĐ1."""
    img = np.zeros((S, S, 3), np.uint8)
    img[:] = hexrgb(base)
    for i, (h, t) in enumerate(patches):
        layer(img, fbm(seed + i, scale) > t, hexrgb(h))
    return img


# ---------------------------------------------------------------------------
def han_camp(rnd):
    """Doanh trại quân Hán: đất nện #C9A66B, mảng sáng/tối nhẹ, mảng cỏ mòn nhỏ #6AA04B, sỏi."""
    img = tones("#C9A66B", [("#D6AD68", 1.0), ("#C9A35A", 1.1), ("#CDA374", 1.2)], 11)
    g = fbm(19, 90)
    layer(img, g > 1.75, hexrgb("#708A40"))
    layer(img, g > 1.95, hexrgb("#6AA04B"))
    im = Image.fromarray(img)
    tufts(im, rnd, 45, [hexrgb("#6AA04B"), hexrgb("#7DB35A")], 14)
    speckle(im, rnd, 26, [hexrgb("#A89A7E"), hexrgb("#8C8579")], 4, 7)
    return im


def rice_field(rnd):
    """Đồng lúa hoang: ruộng khô #C8A866 + hàng gốc rạ khô so le (8 hàng / ô), vết nứt."""
    soil = hexrgb("#C8A866")
    img = tones("#C8A866", [("#E1BD6F", 1.05), ("#C9A35A", 1.0), ("#D6AD68", 1.25)], 21)
    rows = 8
    rh = S // rows
    yy = np.arange(S)[:, None]
    furrow = ((yy % rh) > rh * 0.66) & ((yy % rh) < rh * 0.78)
    furrow = np.broadcast_to(furrow, (S, S)) & (fbm(29, 60) > -0.3)
    layer(img, furrow, hexrgb("#C9A35A"))
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    crack = hexrgb("#A87B2E")
    for _ in range(22):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        pts = [(x, y)]
        for _ in range(rnd.randint(3, 5)):
            x += rnd.uniform(-20, 20)
            y += rnd.uniform(-20, 20)
            pts.append((x, y))
        wrap(d, lambda d, dx, dy, pts=pts: d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=crack, width=2))
    straw = [hexrgb("#E0B23A"), hexrgb("#B9A27E"), hexrgb("#C9A35A")]
    for r in range(rows):
        y0 = r * rh + rh * 0.62
        off = (rh * 0.5) if r % 2 else 0
        for i in range(16):
            x = (i * S / 16 + off + rnd.uniform(-10, 10)) % S
            y = y0 + rnd.uniform(-6, 6)
            if rnd.random() < 0.18:
                continue
            c = rnd.choice(straw)
            sh = shade(c, 0.7)
            bl = [(rnd.uniform(-0.55, 0.55), rnd.uniform(0.7, 1.0)) for _ in range(rnd.randint(4, 6))]
            hh = rnd.uniform(14, 22)

            def f(d, dx, dy, x=x, y=y, c=c, sh=sh, bl=bl, hh=hh):
                for a, l in bl:
                    d.line((x + dx, y + dy, x + dx + a * hh, y + dy - l * hh), fill=sh, width=5)
                for a, l in bl:
                    d.line((x + dx, y + dy, x + dx + a * hh * 0.95, y + dy - l * hh * 0.95), fill=c, width=3)
            wrap(d, f)
    return im


def swamp(rnd):
    """Đầm lầy Cự Lộc: bùn #7A5230, vũng nước đục nhỏ rải rác (#4F6B7A, bờ #5E6670), váng rêu #708A40."""
    img = tones("#7A5230", [("#8A5A34", 1.0), ("#6B4A22", 1.0)], 31)
    w = fbm(33, 110)
    water = hexrgb("#4F6B7A")
    layer(img, w > 0.95, hexrgb("#5A4632"))
    layer(img, w > 1.1, hexrgb("#5E6670"))
    layer(img, w > 1.2, water)
    scum = fbm(34, 40)
    layer(img, (w > 1.2) & (scum > 1.2), hexrgb("#708A40"))
    moss = fbm(35, 100)
    layer(img, (w <= 0.95) & (moss > 1.5), hexrgb("#5F7838"))
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    rip = light(water, 0.35)
    wm = w > 1.45
    cnt = 0
    while cnt < 30:
        x, y = rnd.randrange(S), rnd.randrange(S)
        if not wm[y, x]:
            continue
        cnt += 1
        L = rnd.uniform(10, 18)
        wrap(d, lambda d, dx, dy, x=x, y=y, L=L: d.arc((x + dx - L, y + dy - 4, x + dx + L, y + dy + 4), 200, 340, fill=rip, width=3))
    tufts(im, rnd, 40, [hexrgb("#5E8F45"), hexrgb("#B9A27E")], 14)
    return im


def talisman_forest(rnd):
    """Rừng phù chú: nền tối tím xanh #374C5A, mảng #4A5A78 / #3B585C / #2B2A30, đốm tím #5A2E8F hiếm, vụn giấy bùa."""
    img = tones("#374C5A", [("#4A5A78", 0.9), ("#3B585C", 1.0), ("#2B2A30", 1.55)], 41)
    p = fbm(47, 90)
    layer(img, p > 2.0, hexrgb("#5A2E8F"))
    im = Image.fromarray(img)
    tufts(im, rnd, 45, [hexrgb("#1F4E5F"), hexrgb("#2C677C")], 14)
    speckle(im, rnd, 26, [hexrgb("#6E6A62"), hexrgb("#4A5A78")], 4, 7)
    d = ImageDraw.Draw(im)
    for _ in range(10):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        a = rnd.uniform(-0.6, 0.6)
        wrap(d, lambda d, dx, dy, x=x, y=y, a=a: d.polygon(
            [(x + dx, y + dy), (x + dx + 10, y + dy + a * 10), (x + dx + 10 - a * 5, y + dy + a * 10 + 6), (x + dx - a * 5, y + dy + 6)],
            fill=hexrgb("#E8C547"), outline=shade(hexrgb("#E8C547"), 0.7)))
    return im


def guangzong(rnd):
    """Thành Quảng Tông: sân đất nện vàng #C8A866, mảng #D6AD68 / #DCB17F, mảng đất tường #D8C3A0, đá lát vỡ thưa."""
    img = tones("#C8A866", [("#D6AD68", 0.95), ("#C9A35A", 1.05), ("#D8C3A0", 1.5)], 51)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    stone = hexrgb("#B7AFA0")
    for _ in range(5):
        cx, cy = rnd.uniform(0, S), rnd.uniform(0, S)
        for _ in range(rnd.randint(2, 3)):
            x = cx + rnd.uniform(-50, 50)
            y = cy + rnd.uniform(-30, 30)
            w, h = rnd.uniform(40, 64), rnd.uniform(26, 36)

            def f(d, dx, dy, x=x, y=y, w=w, h=h):
                d.rounded_rectangle((x + dx, y + dy, x + dx + w, y + dy + h), 6, fill=shade(stone, 0.75))
                d.rounded_rectangle((x + dx + 2, y + dy + 2, x + dx + w - 3, y + dy + h - 5), 5, fill=stone)
                d.line((x + dx + 6, y + dy + 5, x + dx + w * 0.6, y + dy + 5), fill=light(stone, 0.3), width=3)
            wrap(d, f)
    tufts(im, rnd, 35, [hexrgb("#B9A27E"), hexrgb("#C9A35A")], 14)
    speckle(im, rnd, 26, [hexrgb("#A89A7E"), hexrgb("#7A5230")], 4, 7)
    return im


def seam_ratio(a):
    a = a.astype(float)
    ix = np.abs(np.diff(a, axis=1)).mean()
    iy = np.abs(np.diff(a, axis=0)).mean()
    return np.abs(a[:, 0] - a[:, -1]).mean() / ix, np.abs(a[0] - a[-1]).mean() / iy


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    _, pal = palette_from_style_guide()
    for i, fn in enumerate([han_camp, rice_field, swamp, talisman_forest, guangzong]):
        a = finish(fn(random.Random(184 + i)), pal)
        Image.fromarray(a).save(out / f"terrain_{fn.__name__}.png")
        Image.fromarray(np.tile(a, (2, 2, 1))).save(out / f"terrain_{fn.__name__}_2x2.png")
        sx, sy = seam_ratio(a)
        print(f"terrain_{fn.__name__}: nối ngang {sx:.2f} dọc {sy:.2f}")


if __name__ == "__main__":
    main()
