"""preview.py — ảnh duyệt map_v5: 3 khung 1024 (guandu · baima · yanjin): terrain 2×2 + decal + prop đặt theo pivot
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
def scene(terrain, decals, props, river=None):
    bg = Image.new("RGBA", (1024, 1024)); t = img(terrain)
    for x in (0, 512):
        for y in (0, 512): bg.paste(t, (x, y))
    if river:
        r = img(river)
        for x in (0, 512): bg.paste(r.crop((0, 0, 512, 400)), (x, 0))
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
gd = scene("terrain_guandu",
    [("decal_guandu_straw", 300, 640), ("decal_guandu_hoofprints", 760, 700), ("decal_guandu_campfire", 520, 820), ("decal_guandu_grain_spill", 860, 900)],
    [("prop_guandu_command_tent", 512, 400), ("prop_guandu_banner_anim", 200, 380), ("prop_guandu_banner_anim", 824, 380),
     ("prop_guandu_tent", 160, 640), ("prop_guandu_tent", 880, 600), ("prop_guandu_weapon_rack", 360, 520), ("prop_guandu_supply_cart", 700, 760),
     ("prop_guandu_catapult", 860, 860), ("prop_guandu_palisade", 128, 1010), ("prop_guandu_palisade", 376, 1010), ("prop_guandu_rampart", 680, 1010), ("HERO", 512, 640)])
bm = scene("terrain_baima",
    [("decal_baima_arrows", 300, 560), ("decal_baima_shield", 700, 760), ("decal_baima_trampled", 520, 360), ("decal_baima_stones", 860, 560)],
    [("prop_baima_chariot_wreck", 300, 360), ("prop_baima_torn_banner", 760, 360), ("prop_baima_spears", 560, 520), ("prop_baima_rocks", 180, 860),
     ("prop_baima_dry_grass", 880, 820), ("prop_baima_dry_grass", 940, 860), ("prop_baima_dry_grass", 420, 980), ("prop_baima_spears", 760, 980), ("HERO", 520, 720)])
yj = scene("terrain_yanjin",
    [("decal_yanjin_cracked_mud", 220, 820), ("decal_yanjin_rope_coil", 560, 560), ("decal_yanjin_footprints", 760, 860), ("decal_yanjin_puddle", 860, 560)],
    [("prop_yanjin_pier", 360, 470), ("prop_yanjin_ferry_anim", 720, 350), ("prop_yanjin_mooring_post", 590, 470), ("prop_yanjin_hut", 200, 720),
     ("prop_yanjin_cargo", 520, 720), ("prop_guandu_banner_anim", 900, 700), ("HERO", 700, 760)], river="terrain_yanjin_river")
out = Image.new("RGB", (3072 + 32, 1024), (40, 30, 24))
for i, s in enumerate((gd, bm, yj)): out.paste(s.convert("RGB"), (i * (1024 + 16), 0))
out.save("preview_map_v5.png"); out.resize((out.width // 2, 512), Image.LANCZOS).save("preview_map_v5_50pct.png")
print("preview_map_v5.png", out.size)
