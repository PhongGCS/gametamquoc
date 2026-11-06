"""Ảnh duyệt: 3 hướng × khung chính mỗi hàng, cạnh hero P1 (hero_chien_nam_p1 + hair_chien_nam) trên nền cỏ, 2x nearest.
  python tools/preview.py <code> [--cell W H] [--rows idle:4,...] [--pick idle:0,walk:2,...]"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw
Q = Path(__file__).resolve().parents[1]
SPR = Q.parents[2] / "client/assets/sprites"
ap = argparse.ArgumentParser()
ap.add_argument("code")
ap.add_argument("--cell", nargs=2, type=int, default=[128, 128])
ap.add_argument("--rows", default="idle:4,walk:6,attack:6,hurt:2,die:6")
ap.add_argument("--pick", default="idle:0,walk:2,attack:2,attack:4,hurt:0,die:5")
ap.add_argument("--src", default=str(Q / "sprites"))
a = ap.parse_args()
CW, CH = a.cell
rows = [r.split(":")[0] for r in a.rows.split(",")]
picks = [(p.split(":")[0], int(p.split(":")[1])) for p in a.pick.split(",")]
grass = Image.open(SPR / "terrain_grass.png").convert("RGBA")
n = len(picks) + 1
W = Image.new("RGBA", (n * CW, 3 * CH + 14))
for x in range(0, W.width, grass.width):
    for y in range(0, W.height, grass.height):
        W.alpha_composite(grass, (x, y))
dr = ImageDraw.Draw(W)
for i, d in enumerate(("down", "up", "side")):
    oy = 14 + i * CH
    hero = Image.open(SPR / f"hero_chien_nam_p1_{d}.png").convert("RGBA").crop((0, 0, 128, 128))
    hero.alpha_composite(Image.open(SPR / f"hair_chien_nam_{d}.png").convert("RGBA").crop((0, 0, 128, 128)))
    # hero cùng pivot: chân hero (64,120) trùng pivot quái (CW/2,120)
    W.alpha_composite(hero, (CW // 2 - 64, oy))
    sh = Image.open(Path(a.src) / f"{a.code}_{d}.png").convert("RGBA")
    for j, (an, f) in enumerate(picks):
        r = rows.index(an)
        W.alpha_composite(sh.crop((f * CW, r * CH, (f + 1) * CW, (r + 1) * CH)), ((j + 1) * CW, oy))
for j, (an, f) in enumerate([("hero P1", 0)] + picks):
    dr.text((j * CW + 3, 2), f"{an} {f}" if j else an, fill=(255, 255, 255, 255))
W = W.resize((W.width * 2, W.height * 2), Image.NEAREST)
out = Q / "preview" / f"preview_{a.code}.png"
W.save(out)
print(out)
