"""Kiểm §10 (màu §6, đáy, mép, mảnh rời, cỡ) + ảnh duyệt cạnh hero P1 (2x) cho mon_ran_dam_lay."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ART = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ART / "tools"))
from process_sprite import palette_from_style_guide
B = Path(__file__).resolve().parents[1]
SP = ART.parent / "client/assets/sprites"
code = "mon_ran_dam_lay"
pal = palette_from_style_guide()[1]
pal_set = {tuple(int(v) for v in c) for c in np.asarray(pal).reshape(-1, 3)}
ROWS = [("idle", 4), ("walk", 6), ("attack", 6), ("hurt", 2), ("die", 6)]
for d in ("down", "up", "side"):
    s = np.asarray(Image.open(B / f"sprites/{code}_{d}.png").convert("RGBA"))
    a = s[..., 3] > 0
    cols = {tuple(c) for c in s[a][:, :3]}
    off = len(cols - pal_set)
    bots, hs, ws, frag = [], [], [], 0
    for r, (nm, nf) in enumerate(ROWS):
        for f in range(nf):
            c = s[r * 128:(r + 1) * 128, f * 128:(f + 1) * 128, 3] > 40
            ys, xs = np.nonzero(c)
            if nm != "die":
                bots.append(ys.max())
            if nm == "idle" and f == 0:
                hs.append(ys.max() - ys.min() + 1); ws.append(xs.max() - xs.min() + 1)
            lab, n = ndimage.label(c, structure=np.ones((3, 3)))
            frag += n - 1
    print(f"{d}: màu ngoài §6 {off} / {len(cols)} màu · đáy (trừ die) min {min(bots)} max {max(bots)} · idle#0 cao {hs[0]} rộng {ws[0]} · mảnh rời {frag}")

# ảnh duyệt: 3 hướng × (idle0, walk 0/2/4, attack 2/3, hurt0, die5) + hero P1 cạnh (cùng hướng), 2x, nền đầm lầy
pick = [(0, 0), (1, 0), (1, 2), (1, 4), (2, 2), (2, 3), (3, 0), (4, 5)]
names = ["idle", "walk#1", "walk#3", "walk#5", "attack#3", "attack#4 (trung)", "hurt", "die#6"]
S = 2
W = (len(pick) + 1) * 128 * S
img = Image.new("RGBA", (W, 3 * 128 * S + 24), (96, 128, 70, 255))
dr = ImageDraw.Draw(img)
for y in range(0, img.height, 6):
    for x in range((y // 6 % 2) * 9, W, 18):
        dr.point((x, y), fill=(84, 112, 62, 255))
for i, d in enumerate(("down", "up", "side")):
    sh = Image.open(B / f"sprites/{code}_{d}.png")
    for j, (r, f) in enumerate(pick):
        c = sh.crop((f * 128, r * 128, f * 128 + 128, r * 128 + 128)).resize((128 * S, 128 * S), Image.NEAREST)
        img.alpha_composite(c, (j * 128 * S, i * 128 * S))
    hero = Image.open(SP / f"hero_chien_nam_p1_{d}.png").crop((0, 0, 128, 128))
    hero.alpha_composite(Image.open(SP / f"hair_chien_nam_{d}.png").crop((0, 0, 128, 128)))
    img.alpha_composite(hero.resize((128 * S, 128 * S), Image.NEAREST), (len(pick) * 128 * S, i * 128 * S))
bar = Image.new("RGBA", (W, 24), (234, 217, 181, 255))
bd = ImageDraw.Draw(bar)
for j, n in enumerate(names + ["hero P1 (so ti le)"]):
    bd.text((j * 128 * S + 8, 6), n, fill=(42, 26, 18, 255))
img.alpha_composite(bar, (0, 3 * 128 * S))
img.convert("RGB").save(B / f"preview_{code}_2x.png")
print("preview", img.size)
