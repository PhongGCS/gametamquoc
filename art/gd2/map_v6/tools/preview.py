"""preview.py — ảnh duyệt map_v6: 3 khung 1024 (xinye · bowang · changban): terrain 2×2 + decal + prop đặt theo pivot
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
xy = scene("terrain_xinye",
    [("decal_xinye_straw", 560, 640), ("decal_xinye_puddle", 300, 900), ("decal_xinye_footprints", 760, 860), ("decal_xinye_cobbles", 880, 640)],
    [("prop_wall_xinye", 320, 360), ("prop_wall_xinye", 960, 360), ("prop_gate_xinye", 640, 360), ("prop_wall_xinye_corner", 100, 360),
     ("prop_wall_xinye_v", 100, 744), ("prop_wall_xinye_v", 100, 1128),
     ("prop_xinye_house", 330, 620), ("prop_xinye_stall", 820, 640), ("prop_xinye_well", 560, 760), ("prop_xinye_jars", 950, 760),
     ("prop_xinye_haystack", 300, 860), ("prop_xinye_fence", 420, 1010), ("prop_xinye_fence", 668, 1010), ("HERO", 640, 640)])
bw = scene("terrain_bowang",
    [("decal_bowang_ash", 560, 600), ("decal_bowang_scorch", 300, 640), ("decal_bowang_fallen_reeds", 820, 860), ("decal_bowang_rocks", 200, 920)],
    [("prop_bowang_cliff", 256, 200), ("prop_bowang_cliff", 752, 200), ("prop_bowang_reeds", 200, 420), ("prop_bowang_reeds_burning_anim", 440, 430),
     ("prop_bowang_reeds_burning_anim", 680, 460), ("prop_bowang_reeds", 900, 440), ("prop_bowang_tree_burnt", 820, 720), ("prop_bowang_rocks", 260, 760),
     ("prop_bowang_reeds_small", 600, 820), ("prop_bowang_reeds_small", 120, 600), ("prop_bowang_cliff", 256, 1020), ("prop_bowang_cliff", 752, 1020), ("HERO", 520, 640)])
cb = scene("terrain_changban",
    [("decal_changban_footprints", 500, 800), ("decal_changban_dropped_cloth", 300, 640), ("decal_changban_skid", 820, 880), ("decal_changban_pebbles", 180, 940)],
    [("prop_changban_willow", 140, 330), ("prop_changban_bridge", 560, 420), ("prop_changban_willow", 930, 350), ("prop_changban_mound", 820, 660),
     ("prop_changban_cart", 300, 760), ("prop_changban_bundles", 470, 690), ("prop_changban_basket", 640, 740), ("prop_changban_mound", 120, 1010),
     ("prop_changban_bundles", 760, 960), ("prop_changban_bridge_broken", 560, 1000), ("HERO", 560, 600)])
out = Image.new("RGB", (3072 + 32, 1024), (40, 30, 24))
for i, s in enumerate((xy, bw, cb)): out.paste(s.convert("RGB"), (i * (1024 + 16), 0))
out.save("preview_map_v6.png"); out.resize((out.width // 2, 512), Image.LANCZOS).save("preview_map_v6_50pct.png")
print("preview_map_v6.png", out.size)
