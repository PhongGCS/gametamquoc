"""Ảnh xem trước: frame chính từng hàng × 3 hướng trên nền cỏ, kèm hero Mãnh Tướng (ô 128) để so tỉ lệ."""
from pathlib import Path
from PIL import Image, ImageDraw
A = Path(__file__).resolve().parents[2]
grass = Image.open(A / "map/sprites/terrain_grass.png").convert("RGBA")
hero = Image.open(A / "buoc2/sprites/hero_chien_nam_down.png").convert("RGBA").crop((0, 0, 128, 128))
KEYS = [("idle", 0, 0), ("walk", 1, 1), ("attack", 2, 2), ("attack", 2, 4), ("hurt", 3, 0), ("die", 4, 5),
        ("skill", 5, 2), ("skill", 5, 3), ("skill", 5, 5)]
W, H = 96 + 200 * len(KEYS), 3 * 256 + 24
bg = Image.new("RGBA", (W, H))
for x in range(0, W, grass.width):
    for y in range(0, H, grass.height):
        bg.alpha_composite(grass, (x, y))
d = ImageDraw.Draw(bg)
for r, dn in enumerate(("down", "up", "side")):
    sh = Image.open(A / f"boss/sprites/boss_trinh_vien_chi_{dn}.png").convert("RGBA")
    y0 = 24 + r * 256
    bg.alpha_composite(hero, (-16, y0 + 128))          # hero: đáy chân cùng đường đất với boss
    for i, (name, row, col) in enumerate(KEYS):
        bg.alpha_composite(sh.crop((col * 256, row * 256, col * 256 + 256, row * 256 + 256)), (96 + i * 200 - 28, y0))
        if r == 0:
            d.text((96 + i * 200 + 60, 4), f"{name} #{col}", fill=(255, 255, 255, 255))
bg.convert("RGB").save(A / "boss/preview_boss_1x.png")
bg.convert("RGB").resize((W // 2, H // 2), Image.LANCZOS).save(A / "boss/preview_boss_50pct.png")
print(bg.size)
