"""preview.py — ảnh duyệt map_v4: 3 khung 1024 (xuzhou · huai_bank · mangdang): terrain 2×2 + decal + prop đặt theo pivot
(giữa đáy, cách đáy 8) + hero P1 so cỡ; khung Từ Châu ghép thử góc thành + tường ngang + tường dọc + cổng. Bản 100% và 50%."""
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
def scene(terrain, decals, props):
    bg = Image.new("RGBA", (1024, 1024)); t = img(terrain)
    for x in (0, 512):
        for y in (0, 512): bg.paste(t, (x, y))
    for n, x, y in decals:
        bg.alpha_composite(img(n), (x - 128, y - 128))
    items = []
    for k, (n, x, y) in enumerate(props):
        im = hero() if n == "HERO" else img(n)
        if n.endswith("_anim"): im = im.crop((0, 0, im.height, im.height))
        items.append((y, k, im, x))
    for y, k, im, x in sorted(items, key=lambda q: (q[0], q[1])):
        bg.alpha_composite(im, (x - im.width // 2, y - (im.height - 8)))
    return bg
xz = scene("terrain_xuzhou",
    [("decal_xuzhou_coins", 520, 760), ("decal_xuzhou_vegetable_litter", 300, 640), ("decal_xuzhou_puddle", 820, 900), ("decal_xuzhou_broken_pots", 160, 940)],
    [("prop_wall_xuzhou", 320, 360), ("prop_wall_xuzhou", 960, 360), ("prop_gate_xuzhou", 640, 360), ("prop_wall_xuzhou_corner", 100, 360),
     ("prop_wall_xuzhou_v", 100, 744), ("prop_wall_xuzhou_v", 100, 1128),
     ("prop_xuzhou_house", 340, 610), ("prop_xuzhou_shop", 880, 640), ("prop_xuzhou_stall_blue", 560, 860), ("prop_xuzhou_stall_brown", 840, 980),
     ("prop_xuzhou_well", 330, 860), ("HERO", 640, 640)])
hb = scene("terrain_huai_bank",
    [("decal_huai_bank_fish_bones", 600, 560), ("decal_huai_bank_footprints", 380, 820), ("decal_huai_bank_pebbles", 860, 820), ("decal_huai_bank_driftwood", 180, 560)],
    [("prop_huai_fish_store", 260, 330), ("prop_huai_hut", 700, 300), ("prop_huai_fish_rack", 900, 470), ("prop_huai_jetty", 520, 980),
     ("prop_huai_boat_anim", 860, 1000), ("prop_huai_mooring_post", 300, 960), ("prop_huai_reeds", 80, 700), ("prop_huai_reeds", 130, 760),
     ("prop_huai_reeds", 960, 700), ("prop_huai_fish_traps", 480, 420), ("HERO", 560, 700)])
md = scene("terrain_mangdang",
    [("decal_mangdang_scree", 200, 700), ("decal_mangdang_bones", 520, 560), ("decal_mangdang_ash_ring", 720, 760), ("decal_mangdang_dry_grass", 880, 560)],
    [("prop_mangdang_cave", 512, 400), ("prop_mangdang_spire", 140, 380), ("prop_mangdang_rocks", 880, 380), ("prop_mangdang_flag_anim", 290, 420),
     ("prop_mangdang_tent", 250, 760), ("prop_mangdang_palisade", 520, 990), ("prop_mangdang_palisade", 768, 990), ("prop_mangdang_loot", 860, 760),
     ("prop_mangdang_rocks", 140, 1000), ("HERO", 560, 640)])
out = Image.new("RGB", (3072 + 32, 1024), (40, 30, 24))
for i, s in enumerate((xz, hb, md)): out.paste(s.convert("RGB"), (i * (1024 + 16), 0))
out.save("preview_map_v4.png"); out.resize((out.width // 2, 512), Image.LANCZOS).save("preview_map_v4_50pct.png")
print("preview_map_v4.png", out.size)
