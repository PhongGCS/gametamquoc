# Lô 2 — ảnh Sử Ký 184 (từ s184_14_3) → 191 (154 nhiệm vụ)

GPT Image 2 low qua `tools/gpt-image.mjs`. **45 lần sinh ≈ 9.540 đ** (40 lưới/ảnh + 5 ảnh làm lại). Ảnh gốc + prompt (`.json`) + log ở `raw/`.
Chưa chép vào client, chưa rig Skeleton2D.

## Chân dung — `portraits/` (63, từ `raw/p_a…p_g`, 7 lưới 3×3)

| Mã | Người | Dùng ở |
|---|---|---|
| doc_buu, dan_an_hy | Đốc Bưu, dân An Hỷ | e185_01 |
| su_gia_trieu_dinh, truong_yen | Sứ giả triều đình, Trương Yên | e185_02 |
| truong_on, bien_chuong, han_toai | Trương Ôn, Biên Chương, Hàn Toại | e185_03 |
| linh_gia_luong_chau | Lính già Lương Châu | e185_04 |
| trieu_hoang | Triệu Hoằng (chỉ hội thoại) | e184_14 |
| dan_te_nam, quan_huyen_tham | Dân Tế Nam, quan huyện tham | e186_01 |
| chu_quan, khach_buon | Chủ quán, khách buôn | e186_02 |
| khu_tinh, dan_truong_sa | Khu Tinh, dân Trường Sa | e187_01 |
| su_gia_u_chau, truong_thuan, cong_ton_toan | Sứ giả U Châu, Trương Thuần, Công Tôn Toản | e187_02, e188_03, e190_12–13, e191_03–04 |
| pho_can, linh_han_duong | Phó Cán, lính Hán Dương | e187_03 |
| kien_thac, vien_thieu | Kiển Thạc, Viên Thiệu (trẻ) | e188_01, e189_01–05, e190_06/14, e191_02 |
| dan_tay_ha, ly_truong_tay_ha | Dân/lý trưởng Tây Hà | e188_02 |
| luu_ngu | Lưu Ngu | e188_03 |
| ha_tien, tran_lam | Hà Tiến, Trần Lâm | e189_01 |
| vien_thuat, truong_nhuong | Viên Thuật (trẻ), Trương Nhượng | e189_02–03, e190_06 |
| man_cong, thieu_de, tran_luu_vuong | Mẫn Cống, Thiếu Đế, Trần Lưu vương | e189_03 |
| linh_tinh_chau, dinh_nguyen, ly_tuc, lu_bo | Lính Tịnh Châu, Đinh Nguyên, Lý Túc, Lữ Bố | e189_04, e190_12–13 |
| vuong_doan, ly_nho | Vương Doãn, Lý Nho | e189_05–06, e190_02 |
| tran_cung, la_ba_xa | Trần Cung, Lã Bá Xa | e189_07 |
| dan_duong_thanh | Dân Dương Thành | e189_08 |
| ve_hoang | Vệ Hoằng | e190_01 |
| cung_nu_vinh_an, duong_co, hoang_nong_vuong | Cung nữ, Đường Cơ, Hoằng Nông vương | e190_02 |
| to_mau | Tổ Mậu | e190_03 |
| linh_han_phuc, ly_giac | Lính bị thương, Lý Giác | e190_04, e190_12 |
| hoa_hung | Hoa Hùng | e190_05–06 |
| tao_hong, tu_vinh | Tào Hồng, Từ Vinh (chỉ tên) | e190_09 |
| linh_ky_chau | Lính Ký Châu | e190_11 |
| lao_giu_mieu | Lão giữ miếu | e191_01 |
| han_phuc, phung_ky | Hàn Phức, Phùng Kỷ | e190_04, e191_02 |
| trieu_van, van_xu | Triệu Vân (trẻ), Văn Xú | e191_04 |
| thich_khach_binh_nguyen | Khách lạ (thích khách) | e191_05 |
| hoang_to, lu_cong | Hoàng Tổ, Lữ Công | e191_06–07 |
| hoan_giai, ton_sach | Hoàn Giai, Tôn Sách (trẻ) | e191_07 |
| dang_mau | Đặng Mậu (lấp ô, e184_04 trước phạm vi) | — |

Dùng lại không vẽ: luu_bi, quan_vu, truong_phi, lu_thuc, tao_thao, ton_kien, hoang_phu_tung (test/), chu_tuan, dong_trac, truong_giac, truong_luong, dan_chay_loan (mau184/).

## NPC đứng — `npc/` (46, `raw/n_a…n_h`: 7 lưới 3×2 + 1 lưới 2×2)
Mọi NPC mới trong reg P01/P02 có mặt ở 184–191 mà chưa có `npc_*`: doc_buu, dan_an_hy, su_gia_trieu_dinh, truong_yen, truong_on, linh_gia_luong_chau, dan_te_nam, chu_quan, khach_buon, dan_truong_sa, su_gia_u_chau, pho_can, linh_han_duong, kien_thac, dan_tay_ha, ly_truong_tay_ha, luu_ngu, ha_tien, tran_lam, vien_thuat, man_cong, thieu_de, tran_luu_vuong, linh_tinh_chau, dinh_nguyen, ly_tuc, lu_bo (bản đứng nói), vuong_doan, ly_nho, tran_cung, la_ba_xa, dan_duong_thanh, ve_hoang, han_phuc, cung_nu_vinh_an, duong_co, hoang_nong_vuong, to_mau, linh_han_phuc, tao_hong, linh_ky_chau, lao_giu_mieu, phung_ky, thich_khach_binh_nguyen, hoan_giai, ton_sach.
Không làm (đã có sprite): luu_bi, quan_vu, truong_phi, tao_thao, ton_kien, cong_ton_toan, vien_thieu, dong_trac, lu_thuc, trieu_van, dan_chay_loan, hoang_phu_tung, *_tt/_qt (mã cũ).

## Icon — `icons/` (9, `raw/i_a` 3×3)
that_tinh_dao (e189_06), khan_do_ton_kien (e190_03), co_phan_phuong (e190_04), chen_ruou_am (e190_06), ngoc_ty (e190_11), thu_mat_phung_ky, an_ky_chau (e191_02), trang_su_ky (codex mọi năm), an_huyen_uy (trong L8, chưa thấy trong items.tsv — làm sẵn). `gach_vun` không cần icon; thu_nha/tuong_dam_tu/kiem_pho_tiep/bao_luong/co_hoang_thien đã có ở mau184.

## Quái — `mon/` (7, hướng xuống; `raw/mon_a`, `mon_b`, `mon_c`)
mon_hac_son_tac_down (e185_02), mon_bach_ba_tac_down (e188_02), mon_khuong_ky_down (e185_03, e187_03), mon_khuong_cung_ky_down (e185_03–04; cưỡi ngựa, giương cung hơi nghiêng ngang), mon_tay_vien_binh_down (e188_01), mon_ngu_lam_quan_down (e189_02), mon_thap_thuong_thi_down (tinh anh, e189_02). Chưa có _side/_up.

## Map — `map/<ma_map>/`
- `luong_chau/` (e185_03–04, e187_03): terrain_luong_chau + 9 đồ vật (raw/pr_luong_chau). Không làm tường (doanh trại, dùng prop_luong_chau_camp_gate).
- `truong_sa/` (e187_01): terrain_truong_sa, prop_wall_truong_sa, _v, prop_gate_truong_sa, prop_watchtower_truong_sa (raw/w_truong_sa 2×2) + 9 đồ vật (đồi chè, tre, nhà, phủ thái thú, lều giặc…).
- `dich_kinh/` (e187_02, e188_03–04, e191_04): terrain, prop_wall_dich_kinh, _v, prop_gate_dich_kinh, prop_beacon_dich_kinh + 9 đồ vật (lều trắng, chuồng ngựa trắng, cờ trắng, thông tuyết, ải Thạch Môn…).
- Biến thể (raw/pr_bien_the_a, _b): `trac_quan@an_hy/` cong_duong, dich_quan, cot_ngua (pt cột ngựa), nha_nguc (Trung Mâu); `hoang_cung@nguyen/` cua_nam_cui (cửa Thanh Tỏa có củi), cung_mon, lu_huong, chuong_ngua (phủ tướng quốc), bia_tap (sân tập Tây Viên); `rung_ba_thuc@hien_son/` vach, go_lan, xe_tang, thuyen_tang, cay; `ben_dien_tan@gioi_kieu/` cau, co_bach_ma, khien_ten, lau (192 cũng dùng).
- Nền đã qua `make_seamless.py` (512, ép bảng màu). Tường dọc `_v` ra dạng mặt đứng hẹp (không phải đoạn chạy dọc top-down) — nếu không hợp thì dựng bằng `make_wall_v.py` từ đoạn ngang như các map trước.

## Tranh Sử Ký — `sk/` (11, 1536×1024)
sk_185_doc_buu, sk_186_te_nam, sk_187_truong_sa, sk_188_bach_ma, sk_189_bac_mang, sk_189_dang_dao, sk_190_toan_tao, sk_190_hoa_hung, sk_190_ho_lao, sk_191_trieu_van, sk_191_hien_son. (sk_190_hoa_hung: Quan Vũ xách đầu bọc vải, mặt đầu lộ ra.)

## Đã làm lại (5 lần sinh)
| Ô | Lý do |
|---|---|
| npc/thieu_de (n_d ô 4) | mũ miện lơ lửng trên đầu → `raw/redo_npc_thieu_de` |
| map/truong_sa/terrain (ter_truong_sa) | mảng cỏ to, tương phản cao, ép màu ra cam gắt → `raw/redo_ter_truong_sa` |
| hien_son_vach, hien_son_go_lan, hien_son_xe_tang (pr_bien_the_b ô 1–3) | ra isometric → sinh đơn nhìn chính diện |
(`raw/ter_truong_sa.png` và các ô cũ vẫn để trong raw, không dùng.)

## Bổ sung (đợt 2, 11 lần sinh, `raw/redo_*`, `raw/mon3_*`; bản cũ ở `raw/old/`)
- `map/truong_sa/prop_truong_sa_stone_lantern` (giống đèn đá Nhật) → bỏ, thay `prop_truong_sa_gieng` (giếng đá có giá gỗ, gàu).
- `prop_nguyen_bia_tap`: vòng màu hiện đại → bia rơm bó tròn trên giá gỗ, chấm đỏ, 2 mũi tên.
- `portraits/han_toai`: làm lại râu bạc, mũ lông (ông già Lương Châu).
- `prop_wall_truong_sa_v`, `prop_wall_dich_kinh_v`: dựng bằng `make_wall_v.py` (bản tường thành chuẩn 256×768 @2x) rồi đổi màu theo tường ngang bằng `art/tools/recolor_wall_v.py <v.png> <wall_ngang.png> <out> [wood]` (dich_kinh: lan can màu gỗ).
- Quái `mon/<mã>_side.png` (nhìn phải), `mon/<mã>_up.png` (sau lưng) cho cả 7 quái; mỗi con 1 lưới 3×1 (xuống/ngang/lưng) `raw/mon3_<mã>`, ô xuống trong lưới bỏ, giữ `_down` cũ. Thập Thường Thị bản ngang trông trẻ hơn bản xuống (chấp nhận).
- Sheet thở NPC: xem `../sheets/` (script `art/tools/make_npc_breath.py`).

## Chưa làm
- Chép vào client/assets (việc của agent khác).
- Năm 192 (truong_an, loan_binh, icon, tranh, dong_trac 189–192): xem `../lo3_192/`.
- Không có góc tường (theo quy tắc); cổng nghiêng `_side` chưa làm.
