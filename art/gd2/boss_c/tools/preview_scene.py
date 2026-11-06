"""Ảnh duyệt boss GĐ2: frame chính từng hàng × 3 hướng trên nền cỏ, cạnh hero P1 Mãnh Tướng (thân P1 + tóc, ô 128).
  python preview_scene.py <code> [cell] [pivot_x pivot_y]"""
import os, sys
from pathlib import Path
from PIL import Image, ImageDraw
A = Path(__file__).resolve().parents[3]                         # art/
CL = A.parent / "client/assets/sprites"
code = sys.argv[1]
C = int(sys.argv[2]) if len(sys.argv) > 2 else 256
px, py = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (C // 2, C - 8)
grass = Image.open(A / "map/sprites/terrain_grass.png").convert("RGBA")
KEYS = [("idle", 0, 0), ("walk", 1, 1), ("attack", 2, 2), ("attack", 2, 4), ("hurt", 3, 0), ("die", 4, 5),
        ("skill", 5, 1), ("skill", 5, 3), ("skill", 5, 5)]
NPC = os.environ.get("NPC")                 # vd npc_vien_thieu: đặt NPC (frame idle 0, ô 128) cạnh hero ở hàng down
BESIDE = os.environ.get("BESIDE")           # vd boss_tao_thao: đặt idle#0 boss gốc cùng hướng cạnh hero để so màu
L0 = 140 + (130 if NPC else 0) + (C - 40 if BESIDE else 0)
step = C - 40
W, H = L0 + step * len(KEYS) + 40, 3 * C + 24
bg = Image.new("RGBA", (W, H))
for x in range(0, W, grass.width):
    for y in range(0, H, grass.height):
        bg.alpha_composite(grass, (x, y))
d = ImageDraw.Draw(bg)
for r, dn in enumerate(("down", "up", "side")):
    sh = Image.open(A / f"gd2/boss_c/sprites/{code}_{dn}.png").convert("RGBA")
    hero = Image.open(CL / f"hero_chien_nam_p1_{dn}.png").convert("RGBA").crop((0, 0, 128, 128))
    hair = Image.open(CL / f"hair_chien_nam_{dn}.png").convert("RGBA").crop((0, 0, 128, 128))
    ground = 24 + r * C + py                                     # đường đất chung (đáy chân)
    bg.alpha_composite(hero, (10, ground - 120)); bg.alpha_composite(hair, (10, ground - 120))
    if NPC and dn == "down":
        bg.alpha_composite(Image.open(CL / f"{NPC}_down.png").convert("RGBA").crop((0, 0, 128, 128)), (140, ground - 120))
    if BESIDE:
        bs = Image.open(A / f"gd2/boss_c/sprites/{BESIDE}_{dn}.png").convert("RGBA").crop((0, 0, C, C))
        bg.alpha_composite(bs, (L0 - step - (C // 2 - px) - 20, ground - py))
        if r == 0:
            d.text((L0 - step + C // 2 - 60, 4), f"{BESIDE} (gốc)", fill=(255, 255, 0, 255))
    for i, (name, row, col) in enumerate(KEYS):
        bg.alpha_composite(sh.crop((col * C, row * C, col * C + C, row * C + C)), (L0 + i * step - (C // 2 - px) - 20, ground - py))
        if r == 0:
            d.text((L0 + i * step + C // 2 - 40, 4), f"{name} #{col}", fill=(255, 255, 255, 255))
out = A / f"gd2/boss_c/preview_{code}.png"
bg.convert("RGB").save(out)
bg.convert("RGB").resize((W // 2, H // 2), Image.LANCZOS).save(A / f"gd2/boss_c/preview_{code}_50pct.png")
print(out, bg.size)
