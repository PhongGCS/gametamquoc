"""Ảnh duyệt tổng preview_quai_v6.png: xếp dọc ảnh duyệt từng quái (mỗi ảnh đã có hero P1 cạnh bên)."""
from pathlib import Path
from PIL import Image, ImageDraw
Q = Path(__file__).resolve().parents[1]
codes = ["mon_thanh_chau_binh", "mon_thuy_quan_kinh_chau", "mon_thiet_lien_binh", "mon_cung_thu_chien_thuyen",
         "mon_giao_long", "mon_hoa_thuyen_cam_tu"]
ims = []
for c in codes:
    im = Image.open(Q / f"preview/preview_{c}.png").convert("RGB")
    if c == "mon_giao_long":
        im = im.resize((1792, int(im.height * 1792 / im.width)))
    lab = Image.new("RGB", (im.width, 26), (234, 217, 181))
    ImageDraw.Draw(lab).text((8, 7), c, fill=(42, 26, 18))
    ims += [lab, im]
W = max(i.width for i in ims)
out = Image.new("RGB", (W, sum(i.height for i in ims)), "white")
y = 0
for i in ims:
    out.paste(i, (0, y)); y += i.height
out.save(Q / "preview_quai_v6.png")
print(out.size)
