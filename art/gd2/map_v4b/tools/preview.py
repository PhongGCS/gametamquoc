"""preview.py — ảnh duyệt mỗi biome: 2×2 terrain + decal rải + prop đặt thử (pivot giữa đáy cách 8 px) + hero P1 so cỡ. Bản 100% và 50%."""
import random
from pathlib import Path
from PIL import Image
CL = Path(__file__).resolve().parents[4] / "client/assets/sprites"
SP = Path("sprites")
def img(n):
    p = SP / f"{n}.png"
    return Image.open(p if p.exists() else CL / f"{n}.png").convert("RGBA")
def hero():
    h = Image.new("RGBA", (128, 128))
    for n in ("hero_chien_nam_p1_down", "hair_chien_nam_down", "hero_chien_nam_p1_fg_down"):
        h.alpha_composite(img(n).crop((0, 0, 128, 128)))
    return h
def scene(name, terrain, decals, props, W=1024, H=1024, extra=None, seed=1):
    bg = Image.new("RGBA", (W, H)); t = img(terrain)
    for x in range(0, W, 512):
        for y in range(0, H, 512): bg.paste(t, (x, y))
    if extra: extra(bg)
    rnd = random.Random(seed)
    for i in range(10):
        dcl = img(decals[i % len(decals)]); bg.alpha_composite(dcl, (rnd.randrange(-60, W - 196), rnd.randrange(-60, H - 196)))
    items = []
    for n, x, y in props:
        im = hero() if n == "HERO" else img(n)
        if n.endswith("_anim"): im = im.crop((0, 0, im.height, im.height))
        items.append((y, im, x))
    for y, im, x in sorted(items, key=lambda q: q[0]):          # vẽ theo y chân (vật sau trước)
        px = 64 if im.width == 128 and im.height == 128 and False else im.width // 2
        py = im.height - 9 if im.width == im.height else 120
        bg.alpha_composite(im, (x - px, y - py))
    return bg.convert("RGB")

def D(b): return [p.stem for p in sorted(SP.glob(f"decal_{b}_*.png"))]
a = scene("hapi_flood", "terrain_hapi_flood", D("hapi_flood"), [
    ("prop_hapi_wall_ruin", 300, 300), ("prop_hapi_dead_tree", 760, 260), ("prop_hapi_flooded_house_anim", 820, 520),
    ("prop_hapi_sandbags", 240, 560), ("prop_hapi_sandbags", 470, 560), ("prop_hapi_boat_wreck_anim", 300, 860),
    ("prop_hapi_dead_tree", 900, 930), ("prop_hapi_flooded_house", 620, 900), ("HERO", 360, 640), ("HERO", 560, 420)])
b = scene("shouchun_palace", "terrain_shouchun_palace", D("shouchun_palace"), [
    ("prop_shouchun_pillar", 130, 330), ("prop_shouchun_pillar", 894, 330), ("prop_shouchun_throne", 512, 470),
    ("prop_shouchun_screen", 200, 620), ("prop_shouchun_lantern", 300, 560), ("prop_shouchun_lantern", 724, 560),
    ("prop_shouchun_censer", 512, 620), ("prop_shouchun_treasure", 820, 640), ("prop_shouchun_chests", 900, 700),
    ("prop_shouchun_pillar", 130, 940), ("prop_shouchun_pillar", 894, 940), ("HERO", 512, 760), ("HERO", 640, 880)], seed=3)
c = Image.new("RGB", (2048 + 16, 1024), (40, 30, 26)); c.paste(a, (0, 0)); c.paste(b, (1040, 0)); c.save("preview_map_v4b.png")
c.resize((c.width // 2, c.height // 2), Image.LANCZOS).save("preview_map_v4b_50pct.png")
