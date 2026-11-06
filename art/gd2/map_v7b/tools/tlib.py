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


