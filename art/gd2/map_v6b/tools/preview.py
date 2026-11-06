"""preview.py — ảnh duyệt map_v6b: 3 khung 1024 (jiangling · chibi): terrain 2×2 + decal + prop đặt theo pivot
(giữa đáy, cách đáy 8) + hero P1 so cỡ; yanjin: dải sông terrain_yanjin_river phía trên. Bản 100% và 50%."""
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
def scene(terrain, decals, props, river=None, ry=(0, 400)):
    bg = Image.new("RGBA", (1024, 1024)); t = img(terrain)
    for x in (0, 512):
        for y in (0, 512): bg.paste(t, (x, y))
    if river:
        r = img(river)
        for x in (0, 512):
            for y in range(ry[0], ry[1], 512): bg.paste(r.crop((0, 0, 512, min(512, ry[1] - y))), (x, y))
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
jl = scene("terrain_jiangling",
    [("decal_jiangling_fishing_net", 200, 600), ("decal_jiangling_planks", 560, 900), ("decal_jiangling_arrows", 760, 640), ("decal_jiangling_puddle", 880, 900)],
    [("prop_jiangling_watergate", 250, 380), ("prop_jiangling_warship_anim", 700, 300), ("prop_jiangling_boat_anim", 870, 400),
     ("prop_jiangling_stakes", 520, 470), ("prop_jiangling_stakes", 900, 470), ("prop_jiangling_store", 300, 760), ("prop_jiangling_tower", 860, 760),
     ("prop_jiangling_banner_anim", 580, 700), ("prop_jiangling_banner_anim", 100, 990), ("HERO", 600, 840)], river="terrain_jiangling_river", ry=(0, 420))
cb = scene("terrain_chibi",
    [("decal_chibi_ash", 300, 400), ("decal_chibi_scorch", 760, 380), ("decal_chibi_burnt_planks", 180, 900), ("decal_chibi_chain", 860, 960)],
    [("prop_chibi_cliff", 512, 290), ("prop_chibi_chained_ships_burning_anim", 470, 690), ("prop_chibi_smoke_anim", 380, 600), ("prop_chibi_smoke_anim", 640, 610),
     ("prop_chibi_fire_boat_burning_anim", 880, 560), ("prop_chibi_fire_boat", 140, 560), ("prop_chibi_wreck", 830, 820), ("prop_chibi_debris", 300, 860),
     ("prop_chibi_chain", 640, 1000), ("prop_chibi_chained_ships", 512, 1010), ("HERO", 120, 420)], river="terrain_chibi_river", ry=(430, 1024))
out = Image.new("RGB", (2048 + 16, 1024), (40, 30, 24))
for i, s in enumerate((jl, cb)): out.paste(s.convert("RGB"), (i * (1024 + 16), 0))
out.save("preview_map_v6b.png"); out.resize((out.width // 2, 512), Image.LANCZOS).save("preview_map_v6b_50pct.png")
print("preview_map_v6b.png", out.size)
