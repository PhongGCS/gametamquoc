"""preview.py — ảnh duyệt map_v7: 3 khung 1024 (jiameng · luofeng · bashu): terrain 2×2 + decal + prop đặt theo pivot
(giữa đáy, cách đáy 8) + hero P1 so cỡ; khung Nghiệp ghép thử góc thành + tường ngang + tường dọc + cổng. Bản 100% và 50%."""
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
jm = scene("terrain_jiameng",
    [("decal_jiameng_hoofprints", 520, 560), ("decal_jiameng_campfire", 800, 760), ("decal_jiameng_gravel", 240, 900), ("decal_jiameng_cracks", 900, 960)],
    [("prop_jiameng_cliff", 24, 300), ("prop_jiameng_gate", 512, 300), ("prop_jiameng_cliff", 1000, 300),
     ("prop_jiameng_command_tent", 300, 600), ("prop_jiameng_banner_anim", 480, 600), ("prop_jiameng_banner_anim", 120, 600),
     ("prop_jiameng_tent", 760, 560), ("prop_jiameng_weapon_rack", 640, 700), ("prop_jiameng_drum", 900, 690),
     ("prop_jiameng_supplies", 220, 820), ("prop_jiameng_tent", 760, 840), ("prop_jiameng_palisade", 380, 1010), ("prop_jiameng_palisade", 628, 1010), ("HERO", 540, 720)])
lf = scene("terrain_luofeng",
    [("decal_luofeng_arrows", 520, 620), ("decal_luofeng_leaves", 260, 560), ("decal_luofeng_roots", 820, 900), ("decal_luofeng_stones", 180, 960)],
    [("prop_luofeng_tree", 120, 260), ("prop_luofeng_tree", 330, 220), ("prop_luofeng_bush", 620, 260), ("prop_luofeng_tree", 880, 250),
     ("prop_luofeng_rocks", 220, 420), ("prop_luofeng_bush", 900, 470), ("prop_luofeng_white_horse", 520, 560), ("prop_luofeng_torn_banner", 700, 640),
     ("prop_luofeng_tree", 90, 720), ("prop_luofeng_rocks", 760, 820), ("prop_luofeng_bush", 300, 900), ("prop_luofeng_tree", 960, 1000), ("prop_luofeng_tree", 560, 1010), ("HERO", 400, 640)])
bs = scene("terrain_bashu",
    [("decal_bashu_moss", 520, 600), ("decal_bashu_mushrooms", 300, 700), ("decal_bashu_branch", 820, 880), ("decal_bashu_puddle", 180, 960)],
    [("prop_bashu_cliff", 256, 200), ("prop_bashu_cliff", 752, 200), ("prop_bashu_ancient_tree", 160, 440), ("prop_bashu_bamboo", 420, 380),
     ("prop_bashu_vines", 880, 430), ("prop_bashu_stream", 620, 500), ("prop_bashu_boulders", 760, 700), ("prop_bashu_fern", 300, 760),
     ("prop_bashu_mist_anim", 540, 800), ("prop_bashu_ancient_tree", 900, 1010), ("prop_bashu_bamboo", 120, 1010), ("prop_bashu_fern", 620, 960), ("HERO", 480, 660)])
out = Image.new("RGB", (3072 + 32, 1024), (40, 30, 24))
for i, s in enumerate((jm, lf, bs)): out.paste(s.convert("RGB"), (i * (1024 + 16), 0))
out.save("preview_map_v7.png"); out.resize((out.width // 2, 512), Image.LANCZOS).save("preview_map_v7_50pct.png")
print("preview_map_v7.png", out.size)
