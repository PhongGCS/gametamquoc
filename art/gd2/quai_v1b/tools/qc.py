"""qc <code> [--cell WxH] [--pivot X,Y]: §10 cho sheet trong sprites/: màu ngoài bảng (1x), chạm mép, mảnh rời,
đáy chân (trừ die) = pivot y-1, cao idle; + ảnh duyệt preview/duyet_<code>.png (cạnh hero chien_nam P1)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
Q = Path(__file__).resolve().parents[1]; ART = Q.parents[1]; SPR = ART.parent / "client/assets/sprites"
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide  # noqa: E402
pal = {tuple(int(v) for v in c) for c in palette_from_style_guide()[1]} | {(0x2A, 0x1A, 0x12)}
code = sys.argv[1]; cw, ch = 128, 128; px, py = 64, 120
for a in sys.argv[2:]:
    if a.startswith("--cell="): cw, ch = map(int, a[7:].split("x"))
    if a.startswith("--pivot="): px, py = map(int, a[8:].split(","))
ROWN = [4, 6, 6, 2, 6, 8]
tiles = []
hero = Image.open(SPR / "hero_chien_nam_p1_down.png").crop((0, 0, 128, 128)).convert("RGBA")
hero.alpha_composite(Image.open(SPR / "hair_chien_nam_down.png").crop((0, 0, 128, 128)).convert("RGBA"))
for d in ("down", "up", "side"):
    im = np.asarray(Image.open(Q / f"sprites/{code}_{d}.png").convert("RGBA"))
    op = im[..., 3] > 0
    bad = sum(1 for c in set(map(tuple, im[op][:, :3])) if c not in pal)
    rows = im.shape[0] // ch
    bots, hs, edge, frag = set(), [], 0, 0
    for r in range(rows):
        for f in range(ROWN[r]):
            c = im[r * ch:(r + 1) * ch, f * cw:(f + 1) * cw, 3]
            if not c.any():
                print(f"  RỖNG {d} hàng {r} frame {f}"); continue
            if c[0].any() or c[-1].any() or c[:, 0].any() or c[:, -1].any(): edge += 1
            lab, n = ndimage.label(c > 40, structure=np.ones((3, 3)))
            if n > 1:
                sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
                if (sz < 0.5 * sz.max()).any(): frag += 1
            ys, xs = np.nonzero(c > 0)
            if r != 4: bots.add(int(ys.max()))
            if r == 0: hs.append(int(ys.max() - ys.min() + 1))
    print(f"{code}_{d}: {im.shape[1]}x{im.shape[0]}, màu ngoài bảng {bad}, chạm mép {edge}, mảnh rời {frag}, "
          f"đáy (trừ die) {sorted(bots)} (pivot y {py}), idle cao {min(hs)}–{max(hs)}")
    # ảnh duyệt: hero | idle0 walk2 atk3 hurt0 die5 [skill 2,5]
    pick = [(0, 0), (1, 2), (2, 3), (3, 0), (4, 5)] + ([(5, 2), (5, 5)] if rows > 5 else [])
    row = Image.new("RGBA", (128 + len(pick) * cw, max(ch, 128)), (125, 179, 90, 255))
    row.alpha_composite(hero, (0, row.height - 128 + (py - 120) if row.height > 128 else 0))
    sh = Image.open(Q / f"sprites/{code}_{d}.png").convert("RGBA")
    for i, (r, f) in enumerate(pick):
        row.alpha_composite(sh.crop((f * cw, r * ch, (f + 1) * cw, (r + 1) * ch)), (128 + i * cw, row.height - ch))
    tiles.append(row)
W = max(t.width for t in tiles); out = Image.new("RGBA", (W, sum(t.height for t in tiles)), (125, 179, 90, 255)); y = 0
for t in tiles: out.alpha_composite(t, (0, y)); y += t.height
(Q / "preview").mkdir(exist_ok=True)
out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(Q / f"preview/duyet_{code}.png")
