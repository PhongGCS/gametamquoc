"""Ảnh trước/sau Lữ Bố: 3 hướng × (idle#0, walk#1, walk#4), TRƯỚC | SAU, cạnh hero P1 (thân + tóc), cùng đường đất.
Phần trên 1x, phần dưới 2x.   python before_after.py -> art/gd2/lubo_fix/before_after_lu_bo.png"""
from pathlib import Path
from PIL import Image, ImageDraw

L = Path(__file__).resolve().parents[1]
A = L.parents[1]
CL = A.parent / "client/assets/sprites"
grass = Image.open(A / "map/sprites/terrain_grass.png").convert("RGBA")
KEYS = [("idle", 0, 0), ("walk", 1, 1), ("walk", 1, 4)]
DIRS = ("down", "up", "side")


def block(scale):
    C, P = 256 * scale, 248 * scale
    step = C - 70 * scale
    hero_w = 110 * scale
    half = hero_w + len(KEYS) * step + 40 * scale
    W, H = 20 + 2 * half, 30 + 3 * (C - 20 * scale)
    bg = Image.new("RGBA", (W, H))
    for x in range(0, W, grass.width):
        for y in range(0, H, grass.height):
            bg.alpha_composite(grass, (x, y))
    d = ImageDraw.Draw(bg)
    for h, (tag, src) in enumerate((("TRUOC", L / "before"), ("SAU", L / "sprites"))):
        x0 = 10 + h * half
        d.text((x0 + 4, 4), f"{tag} ({scale}x)", fill=(255, 255, 255, 255))
        for r, dn in enumerate(DIRS):
            ground = 30 + r * (C - 20 * scale) + P - 30 * scale
            sh = Image.open(src / f"boss_lu_bo_{dn}.png").convert("RGBA")
            hero = Image.open(CL / f"hero_chien_nam_p1_{dn}.png").convert("RGBA").crop((0, 0, 128, 128))
            hair = Image.open(CL / f"hair_chien_nam_{dn}.png").convert("RGBA").crop((0, 0, 128, 128))
            hero.alpha_composite(hair)
            if scale > 1:
                hero = hero.resize((128 * scale, 128 * scale), Image.NEAREST)
            bg.alpha_composite(hero, (x0 - 10 * scale, ground - 120 * scale))
            for i, (_, row, col) in enumerate(KEYS):
                cell = sh.crop((col * 256, row * 256, col * 256 + 256, row * 256 + 256))
                if scale > 1:
                    cell = cell.resize((256 * scale, 256 * scale), Image.NEAREST)
                bg.alpha_composite(cell, (x0 + hero_w + i * step - 60 * scale, ground - P))
        if h == 1:
            d.line([(half + 8, 0), (half + 8, H)], fill=(255, 255, 255, 255), width=2)
    return bg


b1, b2 = block(1), block(2)
out = Image.new("RGB", (max(b1.width, b2.width), b1.height + b2.height + 10), (40, 40, 40))
out.paste(b1.convert("RGB"), (0, 0))
out.paste(b2.convert("RGB"), (0, b1.height + 10))
out.save(L / "before_after_lu_bo.png")
print(L / "before_after_lu_bo.png", out.size)
