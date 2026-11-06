"""Kiểm tra §10 sheet quái nhánh quai_v6: màu ngoài bảng, chiều cao idle, đáy, chạm mép, IoU Godot vs Python.
  python tools/check.py <code> [--cell W H] [--rows idle:4,walk:6,...] [--frames <dir chứa frames + frames_py>]"""
import argparse
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
Q = Path(__file__).resolve().parents[1]
A = Q.parents[1]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide
pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
ap = argparse.ArgumentParser()
ap.add_argument("code")
ap.add_argument("--cell", nargs=2, type=int, default=[128, 128])
ap.add_argument("--rows", default="idle:4,walk:6,attack:6,hurt:2,die:6")
ap.add_argument("--frames", default=str(Q / "godot"))
ap.add_argument("--noiou", action="store_true")
a = ap.parse_args()
CW, CH = a.cell
ROWS = [(r.split(":")[0], int(r.split(":")[1])) for r in a.rows.split(",")]
code = a.code
for d in ("down", "up", "side"):
    for suf in ("", "@2x"):
        p = Q / f"sprites/{code}_{d}{suf}.png"
        if not p.exists():
            continue
        im = np.asarray(Image.open(p).convert("RGBA"))
        op = im[..., 3] > 0
        bad = sum(1 for c in map(tuple, im[op][:, :3]) if c not in pal)
        print(f"{code}_{d}{suf} {im.shape[1]}x{im.shape[0]}: ngoài bảng={bad}", end="; ")
    im = np.asarray(Image.open(Q / f"sprites/{code}_{d}.png").convert("RGBA"))
    hs, bots, edge, frag = [], {}, 0, 0
    for r, (an, n) in enumerate(ROWS):
        for f in range(n):
            c = im[r * CH:(r + 1) * CH, f * CW:(f + 1) * CW, 3] > 0
            if not c.any():
                print(f"[TRỐNG {an}#{f}]", end=" ")
                continue
            ys = np.nonzero(c.any(1))[0]
            bots.setdefault(an, set()).add(int(ys.max()))
            if an == "idle":
                hs.append(ys.max() - ys.min() + 1)
            if c[0].any() or c[-1].any() or c[:, 0].any() or c[:, -1].any():
                edge += 1
            lab, nl = ndimage.label(c, structure=np.ones((3, 3)))
            if nl > 1:
                frag += 1
    print(f"idle cao {min(hs)}–{max(hs)}; đáy " + " ".join(f"{k}:{min(v)}-{max(v)}" for k, v in bots.items())
          + f"; chạm mép {edge}; frame nhiều mảnh {frag}", end="")
    if not a.noiou:
        ious = []
        for an, n in ROWS:
            for f in sorted({0, n // 2, n - 1}):
                gp = Path(a.frames) / f"frames/{code}_{d}/{an}_{f}.png"
                pp = Path(a.frames) / f"frames_py/{code}_{d}/{an}_{f}.png"
                if gp.exists() and pp.exists():
                    g = np.asarray(Image.open(gp).convert("RGBA"))[..., 3] > 127
                    p = np.asarray(Image.open(pp).convert("RGBA"))[..., 3] > 127
                    ious.append((g & p).sum() / max(1, (g | p).sum()))
        print(f"; IoU min {min(ious):.4f} ({len(ious)} frame)" if ious else "; IoU -")
    else:
        print()
