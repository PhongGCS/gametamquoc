"""preview.py — ảnh duyệt map_v7b: 2 khung 1024 (dingjun · hanzhong): terrain 2×2 + decal + prop đặt theo pivot
(giữa đáy, cách đáy 8) + hero P1 so cỡ; khung Nghiệp ghép thử góc thành + tường ngang + tường dọc + cổng. Bản 100% và 50%."""
from pathlib import Path
from PIL import Image
CL = Path("/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/client/assets/sprites")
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
dj = scene("terrain_dingjun",
    [("decal_dingjun_scree", 560, 620), ("decal_dingjun_arrows", 300, 880), ("decal_dingjun_moss_rocks", 820, 900), ("decal_dingjun_pine_needles", 180, 600)],
    [("prop_dingjun_peak", 300, 330), ("prop_dingjun_pine", 640, 300), ("prop_dingjun_peak", 860, 250), ("prop_dingjun_tent", 600, 520),
     ("prop_dingjun_tent", 860, 540), ("prop_dingjun_banner_wei_anim", 730, 560), ("prop_dingjun_banner_xiahou_anim", 470, 540),
     ("prop_dingjun_drum", 740, 640), ("prop_dingjun_rampart", 380, 760), ("prop_dingjun_rampart", 628, 760), ("prop_dingjun_boulders", 140, 760),
     ("prop_dingjun_pine", 920, 900), ("prop_dingjun_rock", 260, 1000), ("prop_dingjun_rock", 700, 990), ("HERO", 520, 880)])
hz = scene("terrain_hanzhong",
    [("decal_hanzhong_cracks", 560, 640), ("decal_hanzhong_moss", 300, 900), ("decal_hanzhong_chicken_bones", 760, 860), ("decal_hanzhong_puddle", 880, 680)],
    [("prop_wall_hanzhong", 320, 360), ("prop_wall_hanzhong", 960, 360), ("prop_gate_hanzhong", 640, 360), ("prop_wall_hanzhong_corner", 100, 360),
     ("prop_wall_hanzhong_v", 100, 744), ("prop_wall_hanzhong_v", 100, 1128),
     ("prop_hanzhong_yamen", 400, 690), ("prop_hanzhong_granary", 820, 800), ("prop_hanzhong_banner_wei_anim", 620, 640), ("prop_hanzhong_censer", 400, 760),
     ("prop_hanzhong_weapon_rack", 260, 900), ("prop_hanzhong_cart", 600, 960), ("prop_hanzhong_crates", 950, 930), ("HERO", 470, 840)])
out = Image.new("RGB", (2048 + 16, 1024), (40, 30, 24))
for i, s in enumerate((dj, hz)): out.paste(s.convert("RGB"), (i * (1024 + 16), 0))
out.save("preview_map_v7b.png"); out.resize((out.width // 2, 512), Image.LANCZOS).save("preview_map_v7b_50pct.png")
print("preview_map_v7b.png", out.size)
