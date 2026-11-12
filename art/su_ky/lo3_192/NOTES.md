# Lô 3 — ảnh Sử Ký năm 192 (32 NV, e192_01–08)

GPT Image 2 low qua `tools/gpt-image.mjs`. **9 lần sinh ≈ 1.900 đ** (đợt chung với bổ sung lô 2: tổng 20 lần ≈ 4.240 đ). Ảnh gốc + prompt + log ở `raw/`. Chưa chép vào client.

## Map `truong_an` — `map/truong_an/`
- `terrain_truong_an` (raw/ter_truong_an → make_seamless 512, contrast 0.7; nối 0.88/0.66) + `_2x2` ghép thử.
- Tường (raw/w_truong_an 2×2): `prop_wall_truong_an` (ngang), `prop_gate_truong_an` (cổng đỏ đinh đồng, lầu 2 tầng), `prop_watchtower_truong_an`, `prop_truong_an_palace_wall` (tường cung đỏ ngói xám, ngang).
- `prop_wall_truong_an_v`: make_wall_v + `art/tools/recolor_wall_v.py` theo tường ngang.
- 9 đồ vật (raw/pr_truong_an 3×3): palace_hall, pavilion, stone_lions (cắt ra 1 con, đặt 2 lần/lật), ding (đỉnh đồng), que_pillars (1 cột khuyết, đặt đôi), lotus_pond, willow, market_stall (chợ, e192_04), weapon_rack.
- Điểm pt_truong_an_cua_bac_dich / cong_tay / cua_thanh_toa dùng cổng + tường cung; cửa Thanh Tỏa có thể dùng lại `lo2_184_191/map/hoang_cung@nguyen/prop_nguyen_cua_nam_cui`.

## Quái — `mon/`
`mon_loan_binh_truong_an_down/_side/_up` (raw/mon3_loan_binh_truong_an 3×1): lính loạn, mũ sắt méo, giáp da nâu, áo đỏ rách, bao tải cướp, đao mẻ. Các quái 192 khác (tay_luong_*, thiet_ve_dong_gia, ly_giac, tien_dang_no_thu, ha_bac_kich_binh, khan_vang*) đã có.

## Icon — `icons/` (raw/i_192 2×1)
`chieu_tru_dong` (cuộn lụa vàng trục gỗ, dây đỏ), `ruou_mung` (vò sành bịt giấy đỏ). Đó là mọi item 192 trong reg/P02/items.tsv.

## Chân dung — `portraits/` (raw/p_192 3×3 + raw/p_lao_nong_quan_trung)
dong_trac_189 (Đổng Trác 189–192: già, béo, râu muối tiêu, áo tướng quốc đen vàng), dieu_thuyen, thai_ung, bao_tin, tuan_uc, quach_di, khuc_nghia, gia_hu, linh_canh_truong_an, lao_nong_quan_trung.
Dùng lại: vuong_doan, lu_bo, ly_tuc, ly_giac, tao_thao, cong_ton_toan, trieu_van, dan_chay_loan.

## NPC đứng — `npc/` (raw/n_192 3×2)
dieu_thuyen, thai_ung (ôm đàn), linh_canh_truong_an, bao_tin, tuan_uc, lao_nong_quan_trung. Sheet thở đã có ở `../sheets/`.

## Tranh Sử Ký — `sk/` (1536×1024)
sk_192_phuong_nghi_dinh (Điêu Thuyền khóc với Lữ Bố ở Phượng Nghi Đình, Đổng Trác ở cổng vườn), sk_192_tru_dong (Lữ Bố cầm chiếu vàng, kích hạ Đổng Trác trước cửa cung).

## Chưa làm
- Cổng nghiêng / góc tường (theo quy tắc không làm góc).
- Ảnh cảnh Thọ Trương (e192_08) dùng dong_lua_hoang có sẵn.
