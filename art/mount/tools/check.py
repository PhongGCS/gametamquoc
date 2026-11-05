"""Kiểm tra §10 sheet thú cưỡi (1x + @2x): màu ngoài bảng, cao/dài idle, đáy, mép ô, mảnh rời, IoU Godot/Python.
  python art/mount/tools/check.py <code> <sheet_dir> [<sheet_dir_python> để so IoU]
Mảnh rời: đếm cả tàn lửa (Xích Thố) riêng — điểm ảnh không viền tách khỏi thân."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from process_sprite import palette_from_style_guide
pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
ROWS = [("idle", 4), ("walk", 6)]
EMBER = {(0xFF, 0xF1, 0xB0), (0xFF, 0x7A, 0x2A), (0xFF, 0xD3, 0x4D)}
code, A = sys.argv[1], Path(sys.argv[2])
B = Path(sys.argv[3]) if len(sys.argv) > 3 else None
for d in ("down", "up", "side"):
    for suf, (W, H) in (("", (160, 128)), ("@2x", (320, 256))):
        g = np.asarray(Image.open(A / f"{code}_{d}{suf}.png").convert("RGBA"))
        p = np.asarray(Image.open(B / f"{code}_{d}{suf}.png").convert("RGBA")) if B else None
        op = g[..., 3] > 0
        bad = sum(1 for c in map(tuple, g[op][:, :3]) if c not in pal)
        ious, bottoms, edges, frags, hs, ws = [], [], 0, [], [], []
        embers = [0]
        for r, (a, n) in enumerate(ROWS):
            for f in range(n):
                al = g[r * H:(r + 1) * H, f * W:(f + 1) * W, 3]
                cg = al > 127
                if p is not None:
                    cp = p[r * H:(r + 1) * H, f * W:(f + 1) * W, 3] > 127
                    ious.append((cg & cp).sum() / max(1, (cg | cp).sum()))
                lab, k = ndimage.label(al > 40, structure=np.ones((3, 3)))
                sz = ndimage.sum(np.ones_like(lab), lab, range(1, k + 1)) if k else [0]
                main = lab == (int(np.argmax(sz)) + 1)
                ys, xs = np.nonzero(main & cg)
                bottoms.append(int(ys.max()))
                if a == "idle":
                    hs.append(ys.max() - ys.min() + 1); ws.append(xs.max() - xs.min() + 1)
                edges += int(max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max()) > 0)
                # mảnh rời: bỏ qua tàn lửa (cụm chỉ gồm màu Lửa §6, không viền) — VFX cố ý
                cell = g[r * H:(r + 1) * H, f * W:(f + 1) * W]
                fr = 0
                for j in range(1, k + 1):
                    if j == int(np.argmax(sz)) + 1:
                        continue
                    cols = {tuple(c) for c in cell[lab == j][:, :3]}
                    if cols <= EMBER:
                        embers[0] += 1
                    else:
                        fr += 1
                frags.append(fr)
        s = (f"{d}{suf}: màu ngoài bảng {bad}, idle cao {min(hs)}-{max(hs)} dài {min(ws)}-{max(ws)}, "
             f"đáy idle {sorted(set(bottoms[:4]))} walk {min(bottoms[4:])}..{max(bottoms[4:])}, chạm mép {edges}, "
             f"mảnh rời {sum(frags)}" + (f" (+ {embers[0]} đốm tàn lửa)" if embers[0] else ""))
        if ious:
            s += f", IoU Godot/Python min {min(ious):.4f}"
        print(s)
