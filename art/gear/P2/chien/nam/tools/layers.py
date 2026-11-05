"""
gear/P2/chien/nam/tools/layers.py — P1 Bố Y (chien_nam): sheet giáp + lớp khăn vấn bằng hiệu ảnh + kiểm tra §10.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P2/chien/nam/tools/layers.py

Vào (Godot đã assemble): gear/P2/chien/nam/work/godot/hero_chien_nam_p2{,full,hair}/..._<dir>{,@2x}.png
Ra gear/P2/chien/nam/sprites/: hero_chien_nam_p2_<dir>.png (đầu chỉ mặt), helm_chien_p2_<dir>.png (khăn vấn + tóc lộ).
Lớp tóc KHÔNG xuất lại: dùng chung gear/sprites/hair_chien_nam_<dir>.png (M0) — chỉ đo độ khớp khi ghép.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[5]          # art/
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402

PAL = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
import os as _os
# hướng nào có ảnh nguồn thì làm (P2 nam: side chờ vẽ lại) — đặt P2_DIRS="down,side,up" để ép
DIRS = tuple(_os.environ.get("P2_DIRS", "down,side,up").split(","))
ROWS = [("idle", 4), ("walk", 6), ("attack", 6), ("cast", 6), ("hurt", 2), ("die", 6), ("gather", 4),
        ("ride_idle", 4), ("ride_walk", 6)]
G = A / "gear/P2/chien/nam/work/godot"
P = A / "gear/P2/chien/nam/work/py"
OUT = A / "gear/P2/chien/nam/sprites"
CODE = "hero_chien_nam_p2"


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
    OUT.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        for suf in ("", "@2x"):
            base = load(G / CODE / f"{CODE}_{d}{suf}.png")
            full = load(G / f"{CODE}full" / f"{CODE}full_{d}{suf}.png")
            hairr = load(G / f"{CODE}hair" / f"{CODE}hair_{d}{suf}.png")
            helm = diff_layer(base, full)
            Image.fromarray(base).save(OUT / f"{CODE}_{d}{suf}.png")
            Image.fromarray(helm).save(OUT / f"helm_chien_p2_{d}{suf}.png")
            e1 = np.any(over(base, helm) != full, -1).sum()
            shared = load(A / f"gear/sprites/hair_chien_nam_{d}{suf}.png")
            comp = over(base, shared)
            e2 = np.any(comp != hairr, -1).sum()
            vis = np.any(np.abs(comp.astype(int) - hairr.astype(int)) > 40, -1).sum()
            bad = off_palette(base) + off_palette(helm)
            print(f"{d}{suf:4s}: ghép giáp+khăn lệch {e1} px; giáp+tóc chung lệch {e2} px "
                  f"(lệch màu > 40: {vis}); màu ngoài §6 {bad}")
        full = load(G / f"{CODE}full" / f"{CODE}full_{d}.png")
        ys = np.nonzero(full[:128, :128, 3].any(1))[0]
        bots, ious = set(), []
        for v in ("", "full", "hair", "dao"):
            g = load(G / f"{CODE}{v}" / f"{CODE}{v}_{d}.png")
            p = load(P / f"{CODE}{v}" / f"{CODE}{v}_{d}.png")
            for r, (_, n) in enumerate(ROWS):
                for f in range(n):
                    cg = g[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    cp = p[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                    ious.append((cg & cp).sum() / max((cg | cp).sum(), 1))
                    if r == 0 and v == "full":
                        bots.add(int(np.nonzero(cg.any(1))[0].max()))
        print(f"{d}: idle#0 cao {ys.max() - ys.min() + 1}px (có khăn), đáy idle {sorted(bots)}, "
              f"IoU Godot/Python min {min(ious):.4f}")


if __name__ == "__main__":
    main()
