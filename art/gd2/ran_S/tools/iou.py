"""IoU alpha Godot vs Python cho mọi frame: iou.py <frames_godot> <frames_py> <code>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
g, p, code = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
worst = []
for d in ("down", "up", "side"):
    for f in sorted((g / f"{code}_{d}").glob("*.png")):
        a = np.asarray(Image.open(f))[..., 3] > 127
        b = np.asarray(Image.open(p / f"{code}_{d}" / f.name))[..., 3] > 127
        worst.append(((a & b).sum() / max(1, (a | b).sum()), f"{d}/{f.stem}"))
worst.sort()
print("frames", len(worst), "IoU min", round(worst[0][0], 5), worst[0][1], "mean", round(np.mean([w for w, _ in worst]), 5))
