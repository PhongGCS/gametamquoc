"""Ảnh duyệt tổng preview_quai_v6b.png (xếp dọc preview từng món) + GIF từng hàng preview/<mã>_<hàng>.gif (3 hướng cạnh nhau, 2x)."""
from pathlib import Path
from PIL import Image
Q = Path(__file__).resolve().parents[1]
items = [("mon_ha_hau_don", 128, "idle:4,walk:6,attack:6,hurt:2,die:6,skill:8"),
         ("mon_hua_chu", 128, "idle:4,walk:6,attack:6,hurt:2,die:6,skill:8"),
         ("mon_ho_bao_ky", 160, "idle:4,walk:6,attack:6,hurt:2,die:6")]
ims = [Image.open(Q / f"preview/preview_{c}.png") for c, _, _ in items]
W = Image.new("RGBA", (max(i.width for i in ims), sum(i.height for i in ims)), (40, 40, 40, 255))
y = 0
for i in ims:
    W.alpha_composite(i, (0, y)); y += i.height
W.save(Q / "preview_quai_v6b.png")
for c, cw, rows in items:
    sh = {d: Image.open(Q / f"sprites/{c}_{d}.png").convert("RGBA") for d in ("down", "up", "side")}
    for r, (an, n) in enumerate(x.split(":") for x in rows.split(",")):
        fr = []
        for f in range(int(n)):
            im = Image.new("RGBA", (cw * 3, 128), (125, 179, 90, 255))
            for k, d in enumerate(("down", "up", "side")):
                im.alpha_composite(sh[d].crop((f * cw, r * 128, (f + 1) * cw, (r + 1) * 128)), (k * cw, 0))
            fr.append(im.resize((cw * 6, 256), Image.NEAREST).convert("RGB"))
        fr[0].save(Q / f"preview/{c}_{an}.gif", save_all=True, append_images=fr[1:], duration=1000 // (12 if an in ("attack", "skill") else 10), loop=0)
print("ok")
