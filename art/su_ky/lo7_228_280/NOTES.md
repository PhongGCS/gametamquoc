# Lô 7 — Sử Ký 228–280, đợt 4–5 (quái)

GPT Image 2 low (`gen.sh`, `--style monster --size 1536x1024`): **7 lưới** 3×2 = 2 quái × 3 hướng; ảnh gốc / prompt / log ở `raw/` (gitignore).
Cắt `art/tools/split_grid.py raw/gN.png 3x2 mon …`; chép client `art/tools/su_ky_to_client.py` (đã thêm lô `lo7_228_280`).

| lưới | A | B |
|---|---|---|
| g1 | cao_cau_ly_binh | vi_cung (boss) |
| g2 | cong_ton_uyen (boss) | ti_dien (boss) |
| g3 | tien_ti_ky (kỵ xạ) | han_tong (boss) |
| g4 | dang_trung (boss) | su_toan (boss) |
| g5 | tan_bo_binh | tan_ky_binh |
| g6 | duong_trieu (boss) | chuy_sat_ngam (vật) |
| g7 | lau_thuyen (vật) | (bản cháy, bỏ) |

Map: đợt 4 `server/src/mapgen/v12.rs`, đợt 5 `v13.rs` (ảnh có sẵn, không sinh nền / tường mới).
