# Lô 4 — Sử Ký 193–208, đợt 1 (quái)

GPT Image 2 low qua `tools/gpt-image.mjs --style monster --size 1536x1024`: **9 lưới** (`gen.sh`, ảnh + prompt + log ở `raw/`, gitignore).
Mỗi lưới 3×2 = 2 quái × 3 hướng (xuống / ngang phải / lưng). Cắt: `art/tools/split_grid.py raw/mN.png 3x2 mon …` → `mon/mon_<mã>_<hướng>.png`.
Chép vào client: `art/tools/su_ky_to_client.py` (lô `lo4_193_208` trong LOTS; tường / nền đã chỉnh bằng su_ky_walls.py / su_ky_terrain.py
nằm trong POST, không bị chép đè).

| lưới | quái A | quái B |
|---|---|---|
| m1 | quan_hoi (boss) | ngo_thuy_quan |
| m2 | ngo_dao_binh | son_viet |
| m3 | nghiem_bach_ho (tinh anh) | ho_xa_nhi (tinh anh; cầm rìu thay kích — chấp nhận) |
| m4 | nguy_thuong_binh | nguy_no_thu |
| m5 | thuan_vu_quynh (tinh anh) | soi_tuyet |
| m6 | cam_pham_tac | xe_ban_da (máy bắn đá, không người) |
| m7 | vien_dam (tinh anh) | cao_can (tinh anh) |
| m8 | hai_tac_quan_thua | o_hoan_thiet_ky |
| m9 | tran_tuu (tinh anh) | (thừa: cung kỵ Ô Hoàn — o_hoan_ky đã có ảnh, bỏ) |

Map đợt 1: `server/src/mapgen/v9.rs` (dùng lại ảnh có sẵn, không sinh nền / tường / đồ vật mới).
