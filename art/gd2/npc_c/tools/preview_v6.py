"""Ảnh duyệt vùng 6: hàng trên hero P1 | 5 NPC (idle 0-3 / talk 0-3); hàng dưới Thất Tinh Đàn (1x, frame 0 + anim 4 frame)
cạnh hero P1 + Gia Cát Lượng đứng trước đàn để so cỡ -> preview_npc_v6.png (×2)."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parents[1]
S = H.parents[2] / "client/assets/sprites"
BG = (125, 179, 90, 255)
names = ["gia_cat_luong", "trieu_van", "tu_thu", "dong_tu_long_trung", "bang_thong"]
hero = Image.open(S / "hero_chien_nam_p1_down.png").crop((0, 0, 128, 128))
hero.alpha_composite(Image.open(S / "hair_chien_nam_down.png").crop((0, 0, 128, 128)))
W = Image.new("RGBA", (128 + 512 * 5, 16 + 256 + 16 + 512), BG)
d = ImageDraw.Draw(W)
W.alpha_composite(hero, (0, 16)); W.alpha_composite(hero, (0, 144)); d.text((4, 2), "hero P1", fill=(0, 0, 0, 255))
for i, n in enumerate(names):
    x0 = 128 + 512 * i
    d.text((x0 + 4, 2), f"npc_{n}  idle 0-3 / talk 0-3", fill=(0, 0, 0, 255))
    W.alpha_composite(Image.open(H / f"sprites/npc_{n}_down.png"), (x0, 16))
y = 16 + 256 + 16
an = Image.open(H / "sprites/prop_that_tinh_dan_anim.png")
d.text((4, y - 14), "prop_that_tinh_dan (frame 0, hero + Gia Cat Luong dung truoc)  |  _anim 4 frame (khung tren)", fill=(0, 0, 0, 255))
W.alpha_composite(Image.open(H / "sprites/prop_that_tinh_dan.png"), (0, y))
W.alpha_composite(hero, (256 - 64 - 90, y + 512 - 128 + 8))
W.alpha_composite(Image.open(H / "sprites/npc_gia_cat_luong_down.png").crop((0, 0, 128, 128)), (256 - 64 + 90, y + 512 - 128 + 8))
for f in range(4):
    W.alpha_composite(an.crop((f * 512 + 96, 130, f * 512 + 416, 300)), (560 + f * 330, y + 20))
    d.text((560 + f * 330, y + 4), f"anim {f}", fill=(0, 0, 0, 255))
W = W.resize((W.width * 2, W.height * 2), Image.NEAREST)
W.convert("RGB").save(H / "preview_npc_v6.png")
print(W.size)
