"""gear/P56/muu/tools/oldnew.py <nam|nu> <p5|p6> — so thân (y ≥ 70, không vũ khí) sheet giáp mới với sheet P1 cùng hero
(client) mọi frame: lệch tâm TB / max, IoU TB."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parents[4]
g, t = sys.argv[1], sys.argv[2]
CL = A.parent / "client/assets/sprites"
ROWS = [4, 6, 6, 6, 2, 6, 4, 4, 6]
for d in ("down", "side", "up"):
    new = np.asarray(Image.open(A / f"gear/P56/muu/{g}/sprites/hero_muu_{g}_{t}_{d}.png"))[..., 3] > 0
    old = np.asarray(Image.open(CL / f"hero_muu_{g}_p1_{d}.png"))[..., 3] > 0
    offs, ious = [], []
    for r, n in enumerate(ROWS):
        for f in range(n):
            a = new[r * 128 + 70:(r + 1) * 128, f * 128:(f + 1) * 128]
            b = old[r * 128 + 70:(r + 1) * 128, f * 128:(f + 1) * 128]
            if not a.any() or not b.any():
                continue
            offs.append(float(np.hypot(*(np.argwhere(a).mean(0) - np.argwhere(b).mean(0)))))
            ious.append((a & b).sum() / (a | b).sum())
    print(f"{g} {t} {d}: so P1, thân y≥70: lệch tâm TB {np.mean(offs):.2f} max {max(offs):.2f} px, IoU TB {np.mean(ious):.3f}")
