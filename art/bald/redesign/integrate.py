"""lưới GPT (3×2, ô 341×512) → ảnh nguồn rig 896×1200 cho từng hero × hướng của 1 phẩm.
Căn thân dưới cổ khớp bald src cũ (IoU), giữ nguyên ĐẦU TRỌC cũ (đa giác head trên cổ) → mặt / lớp tóc / mũ khớp như trước.
  python redesign/integrate.py chien p1"""
import sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from align import key, warp, neck_y
from make_src import load, poly_mask
cls, tier = sys.argv[1:3]
g = Image.open(HERE / f"redesign/raw/{cls}_{tier}_v1.png").convert("RGB")
cw, ch = g.width / 3, g.height / 2
for r, sex in enumerate(["nam", "nu"]):
    hero = f"{cls}_{sex}"
    base = load(HERE.parent / f"rig/specs/hero_{hero}.py")
    for c, d in enumerate(["down", "side", "up"]):
        cell = g.crop((round(c * cw), round(r * ch), round((c + 1) * cw), round((r + 1) * ch)))
        b = key(np.asarray(cell.resize((896, 1344), Image.LANCZOS))[72:1272])
        sp = HERE / f"src/{hero}_{tier}_{d}_bald.png"
        old = HERE / f"redesign/src_old/{sp.name}"
        if not old.exists(): shutil.copy(sp, old)
        o = np.asarray(Image.open(old).convert("RGBA"))
        ny = neck_y(hero, d)
        head = next(p for p in base.DIRS[d]["parts"] if p["name"] == "head")
        HEADM = np.zeros(o.shape[:2] if False else (1200, 896), bool); HEADM[:ny] = True
        om = (o[..., 3] > 127) & HEADM  # căn theo ĐẦU TRỌC (giống hệt nhau) — thân giáp mới khác bóng
        def score(s, dx, dy):
            w = (warp(b, s, dx, dy)[..., 3] > 127) & HEADM
            return (w & om).sum() / max(1, (w | om).sum())
        best = (1, 0, 0)
        for step in (16, 4, 1):
            s0, x0, y0 = best
            cands = [(s, x, y) for s in np.arange(s0 - 0.02 * step / 4, s0 + 0.021 * step / 4, 0.005 * max(1, step / 4))
                     for x in range(x0 - 3 * step, x0 + 3 * step + 1, step) for y in range(y0 - 3 * step, y0 + 3 * step + 1, step)]
            best = max(cands, key=lambda p: score(*p))
        n = warp(b, *best).copy(); n[..., 3] = np.where(n[..., 3] > 127, 255, 0)
        head = next(p for p in base.DIRS[d]["parts"] if p["name"] == "head")
        pm = poly_mask(o.shape, head["poly"]); pm[ny:] = False
        n[pm] = o[pm]  # đầu trọc cũ nguyên vẹn
        Image.fromarray(n).save(sp)
        print(f"{hero}_{tier}_{d}: s={best[0]:.3f} dx={best[1]} dy={best[2]} IoU={score(*best):.3f}")
