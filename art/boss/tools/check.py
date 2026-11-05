"""Kiểm tra §10 cho sheet boss (1x + @2x): màu ngoài bảng, chiều cao idle, đáy, mép ô, mảnh rời, IoU Godot/Python."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from process_sprite import palette_from_style_guide
B = Path(__file__).resolve().parents[1]
pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
ROWS = [("idle", 4), ("walk", 6), ("attack", 6), ("hurt", 2), ("die", 6), ("skill", 8)]
for d in ("down", "up", "side"):
    for suf, C in (("", 256), ("@2x", 512)):
        g = np.asarray(Image.open(B / f"sprites/boss_trinh_vien_chi_{d}{suf}.png").convert("RGBA"))
        p = np.asarray(Image.open(B / f"work/sheet_py/boss_trinh_vien_chi_{d}{suf}.png").convert("RGBA"))
        op = g[..., 3] > 0
        bad = sum(1 for c in map(tuple, g[op][:, :3]) if c not in pal)
        ious, bottoms, edges, frags, hs, ws = [], [], 0, 0, [], []
        for r, (a, n) in enumerate(ROWS):
            for f in range(n):
                cg = g[r * C:(r + 1) * C, f * C:(f + 1) * C, 3] > 127
                cp = p[r * C:(r + 1) * C, f * C:(f + 1) * C, 3] > 127
                ious.append((cg & cp).sum() / max(1, (cg | cp).sum()))
                ys, xs = np.nonzero(cg)
                bottoms.append(ys.max())
                if a == "idle": hs.append(ys.max() - ys.min() + 1); ws.append(xs.max() - xs.min() + 1)
                al = g[r * C:(r + 1) * C, f * C:(f + 1) * C, 3]
                edges += int(max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max()) > 0)
                lab, k = ndimage.label(al > 40, structure=np.ones((3, 3)))
                frags += k - 1
        print(f"{d}{suf}: màu ngoài bảng {bad}, idle cao {min(hs)}-{max(hs)} rộng {max(ws)}, đáy {min(bottoms)}..{max(bottoms)}"
              f" (idle {sorted(set(bottoms[:4]))}), chạm mép {edges}, mảnh rời {frags}, IoU Godot/Python min {min(ious):.4f}")
