"""
gear/tools/layers.py — tách lớp mũ / tóc từ 3 bản render cùng rig (xem gear/specs/gear_common.py) + kiểm tra §10.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/tools/layers.py <hero> <phẩm>
  vd: gear/tools/layers.py chien_nam p3

Vào (Godot, đã assemble): gear/work/godot/hero_<hero>_<p>{,full,hair}/hero_<hero>_<p>{..}_<dir>{,@2x}.png
Ra gear/sprites/:
  hero_<hero>_<p>_<dir>.png   sheet giáp (đầu không mũ: chỉ mặt) — game luôn chồng thêm mũ HOẶC tóc
  helm_<hệ>_<p>_<dir>.png     lớp mũ   = điểm ảnh của bản 'full' khác bản giáp
  hair_<hero>_<dir>.png       lớp tóc  = điểm ảnh của bản 'hair' khác bản giáp (đầu gốc, không mũ)
Lớp lấy theo hiệu ảnh nên đã tự bị tay / vật che đúng từng frame (vd. tay vung qua mặt khi đánh).
Kiểm tra: ghép giáp + mũ == bản full, giáp + tóc == bản hair; 0 màu ngoài §6; đáy idle y = 119;
IoU hình bao Godot vs Python mọi frame.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[4]
B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
DIRS = ("down", "side", "up")
ROWS = [("idle", 4), ("walk", 6), ("attack", 6), ("cast", 6), ("hurt", 2), ("die", 6), ("gather", 4),
        ("ride_idle", 4), ("ride_walk", 6)]


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def diff_layer(base, other):
    m = np.any(base != other, axis=-1)
    out = np.zeros_like(other)
    out[m] = other[m]
    return out


def over(dst, src):
    a = Image.fromarray(dst)
    a.alpha_composite(Image.fromarray(src))
    return np.asarray(a)


def off_palette(im):
    op = im[..., 3] > 0
    return sum(1 for c in map(tuple, im[op][:, :3]) if c not in PAL)


def main():
    hero, tier = sys.argv[1], sys.argv[2]
    klass = hero.split("_")[0]
    G = B / "work/godot"
    P = B / "work/py"
    out = B / "sprites"
    out.mkdir(parents=True, exist_ok=True)
    code = f"hero_{hero}_{tier}"
    for d in DIRS:
        for suf in ("", "@2x"):
            base = load(G / code / f"{code}_{d}{suf}.png")
            full = load(G / f"{code}full" / f"{code}full_{d}{suf}.png")
            hair = load(G / f"{code}hair" / f"{code}hair_{d}{suf}.png")
            helm_l, hair_l = diff_layer(base, full), diff_layer(base, hair)
            Image.fromarray(base).save(out / f"{code}_{d}{suf}.png")
            Image.fromarray(helm_l).save(out / f"helm_{klass}_{tier}_nu_{d}{suf}.png")
            Image.fromarray(hair_l).save(out / f"hair_{hero}_{d}{suf}.png")
            e1 = np.any(over(base, helm_l) != full, -1).sum()
            e2 = np.any(over(base, hair_l) != hair, -1).sum()
            bad = sum(off_palette(x) for x in (base, helm_l, hair_l))
            print(f"{d}{suf:4s}: ghép lại lệch {e1} / {e2} px (mũ / tóc), màu ngoài §6 {bad}")
        # 1x: đáy, chiều cao, IoU Godot/Python
        full = load(G / f"{code}full" / f"{code}full_{d}.png")
        hairs = load(G / f"{code}hair" / f"{code}hair_{d}.png")
        ys = np.nonzero(full[:128, :128, 3].any(1))[0]
        ys2 = np.nonzero(hairs[:128, :128, 3].any(1))[0]
        bots = set()
        ious = []
        for v in ("", "full", "hair"):
            g = load(G / f"{code}{v}" / f"{code}{v}_{d}.png")
            p = load(P / f"{code}{v}" / f"{code}{v}_{d}.png")
            for r, (_, n) in enumerate(ROWS):
                for f in range(n):
                    cg = g[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    cp = p[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    ious.append((cg & cp).sum() / max((cg | cp).sum(), 1))
                    if r == 0 and v == "full":
                        bots.add(int(np.nonzero(cg.any(1))[0].max()))
        print(f"{d}: idle#0 cao {ys.max() - ys.min() + 1}px có mũ / {ys2.max() - ys2.min() + 1}px tóc, "
              f"đáy idle {sorted(bots)}, IoU Godot/Python min {min(ious):.4f}")


if __name__ == "__main__":
    main()
