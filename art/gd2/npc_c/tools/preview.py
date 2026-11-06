"""Ảnh duyệt vùng 4: hero P1 (chiến nam + tóc) | 3 NPC: idle 0-3 (hàng 1), talk 0-3 (hàng 2) -> preview_npc_v4.png (×2)
"""
from pathlib import Path
from PIL import Image, ImageDraw
import sys
H = Path(__file__).resolve().parents[1]
S = H.parents[2] / "client/assets/sprites"
BG = (125, 179, 90, 255)
V = sys.argv[1] if len(sys.argv) > 1 else "v4"
names = {"v4": ["dao_khiem", "mi_truc", "tran_dang"], "v5": ["truong_lieu", "hua_du", "tuan_du"]}[V]
hero = Image.open(S / "hero_chien_nam_p1_down.png").crop((0, 0, 128, 128))
hero.alpha_composite(Image.open(S / "hair_chien_nam_down.png").crop((0, 0, 128, 128)))
W = Image.new("RGBA", (128 * 13, 16 + 256), BG)
d = ImageDraw.Draw(W)
W.alpha_composite(hero, (0, 16)); W.alpha_composite(hero, (0, 144)); d.text((4, 2), "hero P1", fill=(0, 0, 0, 255))
for i, n in enumerate(names):
    sh = Image.open(H / f"sprites/npc_{n}_down.png")
    x0 = 128 + 512 * i
    d.text((x0 + 4, 2), f"npc_{n}  idle 0-3 / talk 0-3", fill=(0, 0, 0, 255))
    W.alpha_composite(sh, (x0, 16))
W = W.resize((W.width * 2, W.height * 2), Image.NEAREST)
W.convert("RGB").save(H / f"preview_npc_{V}.png")
print(W.size)
