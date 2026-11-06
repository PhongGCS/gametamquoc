"""iou <code>...: IoU alpha Godot (frames) vs Python (frames_py) mọi frame mọi hướng; in min."""
import sys, glob, os
import numpy as np
from PIL import Image
G = sys.argv[1]
for code in sys.argv[2:]:
    worst = (1, "")
    n = 0
    for d in ("down", "up", "side"):
        for p in sorted(glob.glob(f"{G}/frames_py/{code}_{d}/*.png")):
            g = f"{G}/frames/{code}_{d}/{os.path.basename(p)}"
            if not os.path.exists(g):
                continue
            a = np.asarray(Image.open(g).convert("RGBA"))[..., 3] > 127
            b = np.asarray(Image.open(p).convert("RGBA"))[..., 3] > 127
            v = (a & b).sum() / max(1, (a | b).sum()); n += 1
            if v < worst[0]:
                worst = (v, f"{d}/{os.path.basename(p)}")
    print(f"{code}: {n} frame, IoU min {worst[0]:.4f} ({worst[1]})")
