"""check <dir_sheet> <code>...: §10 — màu ngoài bảng (1x,@2x), cao idle, đáy, IoU Godot vs Python (nếu có frames Godot)."""
import importlib.util, sys
from pathlib import Path
import numpy as np
from PIL import Image
Q = Path(__file__).resolve().parents[1]; A = Q.parents[1]
sys.path.insert(0, str(A / "tools"))
from process_sprite import palette_from_style_guide
pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]}
G = Q / "godot"; SD = Path(sys.argv[1])
for code in sys.argv[2:]:
    sp = importlib.util.spec_from_file_location("s", Q / f"specs/{code}.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    rows = [(k, v[0]) for k, v in m.ANIM_LIST.items()]
    for d in m.DIRS:
        out = []
        for suf in ("", "@2x"):
            im = np.asarray(Image.open(SD / f"{code}_{d}{suf}.png").convert("RGBA"))
            op = im[..., 3] > 0
            cols = np.unique(im[op][:, :3], axis=0)
            out.append(f"ngoài bảng{suf or '1x'}={sum(1 for c in map(tuple, cols) if c not in pal)}")
        im = np.asarray(Image.open(SD / f"{code}_{d}.png").convert("RGBA")); C = im.shape[0] // len(rows)
        hs, bots = [], []
        for r, (a, n) in enumerate(rows):
            for f in range(n):
                c = im[r * C:(r + 1) * C, f * C:(f + 1) * C, 3] > 0
                ys = np.nonzero(c.any(1))[0]
                if a not in ("die",): bots.append(int(ys.max()))
                if a == "idle": hs.append(int(ys.max() - ys.min() + 1))
        ious = []
        if (G / f"frames/{code}_{d}").exists():
            for a, f in [("idle", 0), ("walk", 2), ("attack", 4), ("hurt", 0), ("die", 5)] + ([("skill", 4)] if "skill" in m.ANIM_LIST else []):
                g = np.asarray(Image.open(G / f"frames/{code}_{d}/{a}_{f}.png").convert("RGBA"))[..., 3] > 127
                p = np.asarray(Image.open(G / f"frames_py/{code}_{d}/{a}_{f}.png").convert("RGBA"))[..., 3] > 127
                ious.append((g & p).sum() / max(1, (g | p).sum()))
        print(f"{code}_{d}: {'; '.join(out)}; cao idle {min(hs)}–{max(hs)}; đáy {min(bots)}–{max(bots)}; IoU min {min(ious) if ious else 'chưa'}")
