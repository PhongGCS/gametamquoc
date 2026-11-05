"""Kiểm tra §10 cho sheet quái người: màu ngoài bảng, chiều cao idle, đáy y=119, IoU Godot vs Python."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide
pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
G = A / "mon_human/godot"
ROWS = [("idle", 4), ("walk", 6), ("attack", 6), ("hurt", 2), ("die", 6)]
for code in sys.argv[1:]:
    for d in ("down", "up", "side"):
        for suf in ("", "@2x"):
            im = np.asarray(Image.open(A / f"mon_human/sprites/{code}_{d}{suf}.png").convert("RGBA"))
            op = im[..., 3] > 0
            bad = sum(1 for c in map(tuple, im[op][:, :3]) if c not in pal)
            print(f"{code}_{d}{suf}: px ngoài bảng màu = {bad}", end="; ")
        im = np.asarray(Image.open(A / f"mon_human/sprites/{code}_{d}.png").convert("RGBA"))
        hs, bots = [], []
        for r, (a, n) in enumerate(ROWS):
            for f in range(n):
                c = im[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 0
                ys = np.nonzero(c.any(1))[0]
                if a != "die":
                    bots.append(ys.max())
                if a == "idle":
                    hs.append(ys.max() - ys.min() + 1)
        dieb = [np.nonzero((im[512:640, f * 128:(f + 1) * 128, 3] > 0).any(1))[0].max() for f in range(6)]
        ious = []
        for a, f in [("idle", 0), ("walk", 2), ("attack", 4), ("hurt", 0), ("die", 5)]:
            g = np.asarray(Image.open(G / f"frames/{code}_{d}/{a}_{f}.png").convert("RGBA"))[..., 3] > 127
            p = np.asarray(Image.open(G / f"frames_py/{code}_{d}/{a}_{f}.png").convert("RGBA"))[..., 3] > 127
            ious.append((g & p).sum() / max(1, (g | p).sum()))
        print(f"idle cao {min(hs)}–{max(hs)}; đáy (trừ die) {sorted(set(bots))}; đáy die {dieb}; IoU min {min(ious):.4f}")
