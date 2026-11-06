"""check.py — §10 cho mọi file 1x trong sprites/: màu ngoài bảng §6, đáy (cao ô − 9), chạm mép, viền magenta, mảnh rời."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from process_sprite import palette_from_style_guide
_, pal = palette_from_style_guide(); P = {tuple(int(v) for v in c) for c in pal}
bad = 0
for f in sorted(Path("sprites").glob("*.png")):
    if "@2x" in f.name or "_2x2" in f.name: continue
    a = np.asarray(Image.open(f).convert("RGBA")); al = a[..., 3] > 0
    off = sum(1 for c in map(tuple, a[al][:, :3]) if c not in P)
    msg = [f"ngoài bảng {off}"] if off else []
    pur = int((np.all(a[..., :3] == (0x5A, 0x2E, 0x8F), -1) & al).sum())
    if pur: msg.append(f"TÍM {pur}")
    if f.name.startswith("terrain_"):
        print(f"{f.name:42s} {a.shape[1]}x{a.shape[0]} {'OK' if not msg else msg}"); bad += bool(msg); continue
    h = a.shape[0]; n = a.shape[1] // h if f.name.endswith("_anim.png") else 1
    w = a.shape[1] // n
    mag = int(((a[..., 0] > 180) & (a[..., 2] > 180) & (a[..., 1] < 110) & al).sum())
    if mag: msg.append(f"magenta {mag}")
    bots = []
    for i in range(n):
        fr = a[:, i * w:(i + 1) * w, 3] > 128
        ys, xs = np.nonzero(fr); bots.append(int(ys.max()))
        lab, k = ndimage.label(ndimage.binary_dilation(fr, iterations=2))
        sizes = ndimage.sum(fr, lab, range(1, k + 1)) if k else []
        tiny = sum(1 for s in sizes if s < 12)
        if tiny and not f.name.startswith(("decal_",)): msg.append(f"f{i} mảnh rời {tiny}")
        edge = fr[0].any() or fr[-1].any() or fr[:, 0].any() or fr[:, -1].any()
        if edge and not f.name.startswith("prop_wall_hanzhong"): msg.append(f"f{i} chạm mép")
    if f.name.startswith("prop_") and max(bots) != h - 9: msg.append(f"đáy {max(bots)} != {h - 9}")
    print(f"{f.name:42s} {a.shape[1]}x{a.shape[0]} n={n} đáy={sorted(set(bots))} {'OK' if not msg else msg}")
    bad += bool(msg)
print("LỖI", bad)
