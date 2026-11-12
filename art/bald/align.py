"""
art/bald/align.py — căn ảnh đầu trọc (GPT Image edit, raw/<hero>_<dir>_v1.png, 1024×1536 từ ảnh mẫu đệm 2:3)
khớp từng điểm ảnh với ảnh rig gốc art/buoc2/work/rgba/<hero>_<dir>_rig_v*.png (896×1200).

1. Xoá nền (màu nền đo ở viền ảnh — GPT có lúc trả hồng nhạt thay vì magenta thuần), viền ám hồng → màu nét.
2. Thu về 896×1344, bỏ 72 px đệm trên / dưới → 896×1200.
3. Dò tỉ lệ + dời (quanh tâm ảnh) cho bóng THÂN dưới cổ trùng ảnh gốc nhất (IoU) — thân không đổi khi cạo tóc.
Ra aligned/<hero>_<dir>.png (RGBA) + in IoU.

  uv run --with pillow --with numpy --with scipy python art/bald/align.py [hero ...]
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parent
RGBA = ART / "buoc2/work/rgba"
HEROES = ["chien_nam", "chien_nu", "muu_nam", "muu_nu", "cung_nam", "cung_nu"]
DIRS = ["down", "side", "up"]
OUTLINE = (59, 36, 22)


def orig_path(hero, d):
    return sorted(RGBA.glob(f"{hero}_{d}_rig_v*.png"))[-1]


def neck_y(hero, d):
    s = importlib.util.spec_from_file_location(f"hero_{hero}", ART / f"rig/specs/hero_{hero}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return int(m.DIRS[d]["bones"]["head"][1][1])


def key(rgb):
    a = rgb.astype(int)
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(-1))
    alpha = np.where(dist > 80, 255, 0).astype(np.uint8)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    fringe = (alpha > 0) & (dist < 150) & (r > 140) & (b > 110) & (g < r - 50)
    out = np.dstack([rgb, alpha]).copy()
    out[fringe, :3] = OUTLINE
    return out


def warp(img, s, dx, dy, c=(448.0, 600.0)):
    # ảnh đích (x, y) lấy từ nguồn ((x - c - t) / s + c)
    inv = 1.0 / s
    coeffs = (inv, 0, c[0] - (c[0] + dx) * inv, 0, inv, c[1] - (c[1] + dy) * inv)
    return np.asarray(Image.fromarray(img).transform(img.shape[1::-1], Image.AFFINE, coeffs, resample=Image.BILINEAR))


def main():
    heroes = sys.argv[1:] or HEROES
    (HERE / "aligned").mkdir(exist_ok=True)
    for hero in heroes:
        for d in DIRS:
            o = np.asarray(Image.open(orig_path(hero, d)).convert("RGBA"))
            raw = Image.open(HERE / f"raw/{hero}_{d}_v1.png").convert("RGB")
            b = np.asarray(raw.resize((896, 1344), Image.LANCZOS))[72:72 + 1200]
            b = key(b)
            ny = neck_y(hero, d)
            om = o[..., 3] > 127
            om[: ny + 40] = False

            def score(s, dx, dy, img=b, mask=om, k=1):
                w = warp(img, s, dx / k, dy / k, c=(448.0 / k, 600.0 / k))[..., 3] > 127
                w[: (ny + 40) // k] = False
                return (w & mask).sum() / max(1, (w | mask).sum())
            # dò thô trên ảnh 1/4 (khoảng rộng: GPT có lúc dời hình tới ~90 px), rồi tinh ở cỡ thật
            k = 4
            bs = np.asarray(Image.fromarray(b).resize((224, 300), Image.NEAREST))
            oms = np.asarray(Image.fromarray(om.astype(np.uint8) * 255).resize((224, 300), Image.NEAREST)) > 127
            best = max(((s, dx, dy) for s in np.arange(0.92, 1.081, 0.01) for dx in range(-32, 33, 4)
                        for dy in range(-92, 45, 4)), key=lambda p: score(*p, img=bs, mask=oms, k=k))
            s0, x0, y0 = best
            best = max(((s, dx, dy) for s in np.arange(s0 - 0.01, s0 + 0.0101, 0.0025)
                        for dx in range(x0 - 4, x0 + 5, 2) for dy in range(y0 - 4, y0 + 5, 2)), key=lambda p: score(*p))
            s0, x0, y0 = best
            best = max(((s0, dx, dy) for dx in range(x0 - 1, x0 + 2) for dy in range(y0 - 1, y0 + 2)), key=lambda p: score(*p))
            al = warp(b, *best)
            al = al.copy()
            al[..., 3] = np.where(al[..., 3] > 127, 255, 0)
            Image.fromarray(al).save(HERE / f"aligned/{hero}_{d}.png")
            print(f"{hero}_{d}: s={best[0]:.4f} dx={best[1]} dy={best[2]} IoU thân={score(*best):.4f}")


if __name__ == "__main__":
    main()
