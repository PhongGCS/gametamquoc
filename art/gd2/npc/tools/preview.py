"""Ảnh duyệt: hero P1 (chiến nam + tóc) | 8 NPC idle#0 + talk#1 | xe tù 4 frame -> gd2/npc/preview_npc_gd2.png (×2, có tên)."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parents[1]
S = H.parents[2] / "client/assets/sprites"
BG = (125, 179, 90, 255)
names = "lu_thuc dong_trac quan_y tram_dich tao_thao vien_thieu cong_ton_toan ton_kien".split()
hero = Image.open(S / "hero_chien_nam_p1_down.png").crop((0, 0, 128, 128))
hero.alpha_composite(Image.open(S / "hair_chien_nam_down.png").crop((0, 0, 128, 128)))
cols = [("hero P1", hero, hero)]
for n in names:
    sh = Image.open(H / f"sprites/npc_{n}_down.png")
    cols.append((n, sh.crop((0, 0, 128, 128)), sh.crop((128, 128, 256, 256))))
W = Image.new("RGBA", (128 * len(cols), 128 * 2 + 16 + 256 + 16), BG)
d = ImageDraw.Draw(W)
for i, (n, a, b) in enumerate(cols):
    W.alpha_composite(a, (128 * i, 16)); W.alpha_composite(b, (128 * i, 144))
    d.text((128 * i + 4, 2), n, fill=(0, 0, 0, 255))
xe = Image.open(H / "sprites/prop_xe_tu_anim.png")
W.alpha_composite(hero, (0, 288 + 128 - 0))
for f in range(4):
    W.alpha_composite(xe.crop((256 * f, 0, 256 * f + 256, 256)), (128 + 256 * f, 288))
d.text((132, 276), "prop_xe_tu_anim f0-3 (hero left for scale)", fill=(0, 0, 0, 255))
d.text((4, 276), "row1 idle0 / row2 talk1", fill=(0, 0, 0, 255))
W = W.resize((W.width * 2, W.height * 2), Image.NEAREST)
W.convert("RGB").save(H / "preview_npc_gd2.png")
print(W.size)
