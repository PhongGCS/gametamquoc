"""
art/tools/su_ky_terrain.py — chỉnh nền 2 map Sử Ký (không sinh ảnh mới).

  uv run --python 3.12 --with pillow --with numpy python art/tools/su_ky_terrain.py client/assets/sprites

* terrain_uyen_thanh: bản AI cam gắt, vân vết bánh xe / mũi tên lặp dày → làm mờ chi tiết nhỏ (gaussian 2.2 trộn 70%),
  co tương phản về std ≈ 12, kéo màu trung bình về gần terrain_guangzong (đất vàng Quảng Tông), giảm bão hòa.
* terrain_luong_chau: phẳng, đơn điệu → thêm mảng sáng / tối / xám-xanh tần số thấp (sóng sin chu kỳ nguyên trên 512 px
  nên vẫn lặp liền mép) + vài cụm sỏi nhỏ (vẽ lặp quanh mép).
Bản gốc lưu ở art/su_ky/terrain_src/ (lần đầu chạy), chạy lại luôn đọc từ bản gốc.
"""

import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def keep(out, name):
    d = Path(__file__).resolve().parents[1] / "su_ky" / "terrain_src"
    d.mkdir(parents=True, exist_ok=True)
    if not (d / name).exists():
        shutil.copy(out / name, d / name)
    return Image.open(d / name).convert("RGB")


def wrap_blur(im, r):
    w, h = im.size
    big = Image.new("RGB", (w * 3, h * 3))
    for x in range(3):
        for y in range(3):
            big.paste(im, (x * w, y * h))
    return big.filter(ImageFilter.GaussianBlur(r)).crop((w, h, 2 * w, 2 * h))


def uyen(out):
    im = keep(out, "terrain_uyen_thanh.png")
    a = np.asarray(im).astype(float)
    # mũi tên / que gãy = vệt tối nhỏ: điểm tối hơn nền quanh (blur 6) quá 40 → thay bằng nền
    bg = np.asarray(wrap_blur(im, 6)).astype(float)
    dark = (a.mean(-1) - bg.mean(-1)) < -40
    dark = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    a[dark] = bg[dark]
    im = Image.fromarray(a.astype(np.uint8))
    b = np.asarray(wrap_blur(im, 2.2)).astype(float)
    a = a * 0.5 + b * 0.5
    m = a.mean((0, 1))
    target = np.array([196.0, 162.0, 104.0])
    s = a.std((0, 1)).mean()
    a = (a - m) * (12.0 / s) + target
    g = a.mean(-1, keepdims=True)
    a = g + (a - g) * 0.85
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out / "terrain_uyen_thanh.png")


def luong(out):
    im = keep(out, "terrain_luong_chau.png")
    a = np.asarray(im).astype(float)
    n = a.shape[0]
    yy, xx = np.mgrid[0:n, 0:n] / n * 2 * np.pi
    rng = np.random.default_rng(185)
    f = np.zeros((n, n))
    for _ in range(7):
        kx, ky = rng.integers(1, 4, 2)
        f += np.sin(kx * xx + ky * yy + rng.uniform(0, 6.28)) * rng.uniform(0.5, 1.0)
    f /= np.abs(f).max()
    g = np.zeros((n, n))
    for _ in range(5):
        kx, ky = rng.integers(2, 6, 2)
        g += np.sin(kx * xx - ky * yy + rng.uniform(0, 6.28))
    g /= np.abs(g).max()
    a = a * (1 + 0.09 * f[..., None])                                  # mảng sáng / tối
    gray = np.array([168.0, 158.0, 128.0])                             # mảng đất xám-xanh (cỏ cháy)
    k = np.clip(g - 0.35, 0, 1)[..., None] * 0.55
    a = a * (1 - k) + gray * k
    # cụm sỏi (lặp liền mép)
    for _ in range(26):
        cx, cy = rng.integers(0, n, 2)
        for _ in range(rng.integers(3, 7)):
            x, y = (cx + rng.integers(-14, 15)) % n, (cy + rng.integers(-10, 11)) % n
            r = rng.integers(2, 4)
            for dy in range(-r, r + 1):
                for dx in range(-r - 1, r + 2):
                    if dx * dx / (r + 1) ** 2 + dy * dy / r**2 <= 1:
                        px, py = (x + dx) % n, (y + dy) % n
                        sh = 0.72 if dy > 0 else 0.92
                        a[py, px] = a[py, px] * 0.2 + np.array([150.0, 138.0, 118.0]) * sh * 0.8
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out / "terrain_luong_chau.png")


if __name__ == "__main__":
    o = Path(sys.argv[1])
    uyen(o)
    luong(o)
