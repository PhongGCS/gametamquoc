"""Ảnh duyệt tổng preview_quai_v7.png: xếp dọc ảnh duyệt từng quái (mỗi ảnh đã có hero P1 cạnh bên)."""
from pathlib import Path
from PIL import Image, ImageDraw
Q = Path(__file__).resolve().parents[1]
codes = ["mon_ich_chau_binh", "mon_no_thu_lac_thanh", "mon_bao_den_ba_thuc", "mon_tran_gam_thuc_son",
         "mon_nguy_binh_han_trung", "mon_phuc_binh_dinh_quan", "mon_ho_ve_quan"]
ims = []
for c in codes:
    im = Image.open(Q / f"preview/preview_{c}.png").convert("RGB")
    lab = Image.new("RGB", (im.width, 26), (234, 217, 181))
    ImageDraw.Draw(lab).text((8, 7), c, fill=(42, 26, 18))
    ims += [lab, im]
W = max(i.width for i in ims)
out = Image.new("RGB", (W, sum(i.height for i in ims)), "white")
y = 0
for i in ims:
    out.paste(i, (0, y)); y += i.height
out.save(Q / "preview_quai_v7.png")
print(out.size)
