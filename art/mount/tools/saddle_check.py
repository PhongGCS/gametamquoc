"""Đo điểm yên mọi frame: biến đổi toàn cục của xương "body" (đặt đúng điểm yên) từ rigdata (cùng dữ liệu .tscn
Godot render) -> toạ độ ô 1x. Kèm đo thực nghiệm trên frame render 4x: dịch chuyển của mảng yên (khớp mẫu) giữa các frame.
  python art/mount/tools/saddle_check.py <code>"""
import json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
G = Path(os.environ.get("RIG_GODOT", Path(__file__).resolve().parents[1] / "godot"))
code = sys.argv[1]
for d in ("down", "up", "side"):
    r = json.loads((G / f"rigdata_{code}_{d}.json").read_text())
    tr, pts = None, []
    for a, v in r["anims"].items():
        t = v["tracks"]
        for f in range(v["frames"]):
            # body là con của root, root là con của Skeleton (gốc = feet4)
            gx, gy, ang = r["feet4"][0], r["feet4"][1], 0.0
            for b in ("root", "body"):
                p = t[f"{r['bone_path'][b]}:position"][f]
                rot = t[f"{r['bone_path'][b]}:rotation"][f]
                c, s = math.cos(ang), math.sin(ang)
                gx, gy = gx + c * p[0] - s * p[1], gy + s * p[0] + c * p[1]
                ang += rot
            pts.append((a, f, gx / 4, gy / 4))
    xs = [p[2] for p in pts]; ys = [p[3] for p in pts]
    # thực nghiệm: khớp mẫu vùng quanh yên (frame Godot 4x) so với idle_0
    fr = G / "frames" / f"{code}_{d}"
    ref = np.asarray(Image.open(fr / "idle_0.png"))[..., 3].astype(float)
    sx, sy = round(xs[0] * 4), round(ys[0] * 4)
    win = ref[sy - 24:sy + 24, sx - 40:sx + 40]
    worst = 0
    for a, f, *_ in pts:
        im = np.asarray(Image.open(fr / f"{a}_{f}.png"))[..., 3].astype(float)
        best = min(((np.abs(im[sy - 24 + dy:sy + 24 + dy, sx - 40 + dx:sx + 40 + dx] - win).mean(), abs(dx) + abs(dy))
                    for dy in range(-6, 7) for dx in range(-6, 7)))
        worst = max(worst, best[1])
    print(f"{d}: yên 1x x {min(xs):.3f}..{max(xs):.3f}, y {min(ys):.3f}..{max(ys):.3f} ({len(pts)} frame); "
          f"lệch khớp mẫu lớn nhất {worst} px @4x")
