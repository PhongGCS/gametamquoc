"""preview.py — ảnh duyệt map_v5b: 2 khung 1024 (wuchao · ye_snow): terrain 2×2 + decal + prop đặt theo pivot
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
wc = scene("terrain_wuchao",
    [("decal_wuchao_ash", 560, 600), ("decal_wuchao_grain", 300, 640), ("decal_wuchao_scorch", 820, 860), ("decal_wuchao_torn_sack", 200, 920)],
    [("prop_wuchao_granary", 300, 330), ("prop_wuchao_grain_stack", 720, 300), ("prop_wuchao_grain_stack_burning_anim", 880, 560),
     ("prop_wuchao_smoke_anim", 900, 470), ("prop_wuchao_grain_stack_burnt", 620, 760), ("prop_wuchao_shelter", 340, 760), ("prop_wuchao_sacks", 520, 420),
     ("prop_wuchao_sacks", 120, 560), ("prop_wuchao_fence", 128, 1010), ("prop_wuchao_fence", 384, 1010), ("prop_wuchao_fence", 640, 1010), ("HERO", 560, 640)])
ye = scene("terrain_ye_snow",
    [("decal_ye_snow_drift", 520, 760), ("decal_ye_snow_footprints", 300, 640), ("decal_ye_snow_ice", 820, 900), ("decal_ye_snow_pine_twigs", 400, 940)],
    [("prop_wall_ye", 320, 360), ("prop_wall_ye", 960, 360), ("prop_gate_ye", 640, 360), ("prop_wall_ye_corner", 100, 360),
     ("prop_wall_ye_v", 100, 744), ("prop_wall_ye_v", 100, 1128),
     ("prop_ye_house", 340, 610), ("prop_ye_pine", 880, 620), ("prop_ye_pine", 960, 760), ("prop_ye_firewood", 560, 880), ("prop_ye_banner_vien_frozen", 500, 560),
     ("prop_ye_banner_vien_frozen", 780, 560), ("prop_ye_snow_rock", 300, 860), ("HERO", 640, 680)])
out = Image.new("RGB", (2048 + 16, 1024), (40, 30, 24))
for i, s in enumerate((wc, ye)): out.paste(s.convert("RGB"), (i * (1024 + 16), 0))
out.save("preview_map_v5b.png"); out.resize((out.width // 2, 512), Image.LANCZOS).save("preview_map_v5b_50pct.png")
print("preview_map_v5b.png", out.size)
