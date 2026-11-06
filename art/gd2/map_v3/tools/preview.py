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
    bg = bg.convert("RGB"); bg.save(f"preview_{name}.png"); bg.resize((W // 2, H // 2), Image.LANCZOS).save(f"preview_{name}_50pct.png")

def D(b): return [p.stem for p in sorted(SP.glob(f"decal_{b}_*.png"))]
scene("allied_camp", "terrain_allied_camp", D("allied_camp"), [
    ("prop_allied_command_tent", 512, 330), ("prop_banner_vien_anim", 200, 300), ("prop_banner_tao_anim", 820, 300),
    ("prop_allied_tent_white", 170, 600), ("prop_allied_tent_red", 430, 640), ("prop_allied_tent_blue", 860, 620),
    ("prop_banner_ton", 300, 560), ("prop_banner_cong_ton", 640, 560), ("prop_banner_luu", 960, 560),
    ("prop_war_drum", 640, 420), ("prop_allied_weapon_rack", 360, 420), ("prop_supply_stack", 120, 860), ("prop_fire", 520, 820),
    ("HERO", 610, 830), ("HERO", 470, 440)])
def river(bg):
    w = img("terrain_water").crop((0, 0, 512, 512)).resize((512, 512))
    for x in range(0, 1024, 512): bg.paste(w.crop((0, 0, 512, 170)), (x, 560))
scene("sishui_road", "terrain_sishui_road", D("sishui_road"), [
    ("prop_hulao_cliff", 200, 250), ("prop_mine_wall", 620, 230), ("prop_cliff", 900, 260),
    ("prop_boulders", 200, 520), ("prop_stele", 520, 470), ("prop_cart_wreck", 800, 520), ("prop_rock", 380, 900),
    ("prop_sishui_reeds", 120, 750), ("prop_sishui_reeds", 680, 760), ("prop_sishui_reeds", 900, 745), ("prop_pine", 860, 940),
    ("HERO", 600, 520), ("HERO", 300, 900)], extra=river)
scene("luoyang_burning", "terrain_luoyang_burning", D("luoyang_burning"), [
    ("prop_burnt_house_1", 220, 330), ("prop_blaze_big_anim", 250, 345), ("prop_smoke_anim", 210, 210),
    ("prop_burnt_house_2", 560, 330), ("prop_blaze_anim", 600, 345), ("prop_burnt_house_1", 880, 340), ("prop_blaze_big_anim", 860, 350), ("prop_smoke_anim", 900, 230),
    ("prop_rubble", 260, 700), ("prop_blaze_anim", 300, 690), ("prop_burnt_cart", 640, 720), ("prop_tree_burnt", 900, 760),
    ("HERO", 470, 650), ("HERO", 760, 930)])
scene("ruined_palace", "terrain_ruined_palace", D("ruined_palace"), [
    ("prop_pillar_broken", 150, 320), ("prop_pillar_broken", 870, 320), ("prop_pillar_fallen", 300, 760),
    ("prop_palace_well_anim", 520, 420), ("prop_bronze_ding", 760, 700), ("prop_pillar_fallen", 820, 960), ("prop_smoke_anim", 120, 920),
    ("HERO", 670, 440), ("HERO", 520, 760)])
def hulao_line(bg):
    pass
items = [("prop_hulao_gate", 512, 420), ("prop_hulao_wall_corner", 60, 420)]
x = 512 - 250 - 192
while x > 60: items.append(("prop_hulao_wall", x, 419)); x -= 384
x = 512 + 250 + 192
while x < 1024 + 192: items.append(("prop_hulao_wall", x, 419)); x += 384
items += [("prop_hulao_cliff", 200, 760), ("prop_hulao_cliff", 860, 800), ("prop_boulders", 520, 940), ("prop_banner_vien", 380, 560),
          ("HERO", 512, 560), ("HERO", 700, 680)]
scene("hulao", "terrain_hulao", D("hulao"), items)
