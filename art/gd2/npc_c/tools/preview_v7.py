"""Ảnh duyệt vùng 7: hàng 1 hero P1 | 3 NPC mới (idle 0-3 / talk 0-3); hàng 2 Gia Cát Lượng + Triệu Vân TRƯỚC (work/before) | SAU
-> preview_npc_v7.png (×2)."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parents[1]
S = H.parents[2] / "client/assets/sprites"
BG = (125, 179, 90, 255)
hero = Image.open(S / "hero_chien_nam_p1_down.png").crop((0, 0, 128, 128))
hero.alpha_composite(Image.open(S / "hair_chien_nam_down.png").crop((0, 0, 128, 128)))
W = Image.new("RGBA", (128 + 512 * 4, 2 * (16 + 256)), BG)
d = ImageDraw.Draw(W)
for y in (16, 144, 288, 416):
    W.alpha_composite(hero, (0, y))
d.text((4, 2), "hero P1", fill=(0, 0, 0, 255))
for i, n in enumerate(["hoang_trung", "phap_chinh", "su_gia_luu_chuong"]):
    x0 = 128 + 512 * i
    d.text((x0 + 4, 2), f"npc_{n}  idle 0-3 / talk 0-3", fill=(0, 0, 0, 255))
    W.alpha_composite(Image.open(H / f"sprites/npc_{n}_down.png"), (x0, 16))
for i, (lab, f) in enumerate([("gia_cat_luong TRUOC", "work/before/npc_gia_cat_luong_down.png"), ("gia_cat_luong SAU (luan can)", "sprites/npc_gia_cat_luong_down.png"),
                              ("trieu_van TRUOC", "work/before/npc_trieu_van_down.png"), ("trieu_van SAU (thuong 1 mui)", "sprites/npc_trieu_van_down.png")]):
    x0 = 128 + 512 * i
    d.text((x0 + 4, 274), lab, fill=(0, 0, 0, 255))
    W.alpha_composite(Image.open(H / f), (x0, 288))
W = W.resize((W.width * 2, W.height * 2), Image.NEAREST)
W.convert("RGB").save(H / "preview_npc_v7.png")
print(W.size)
