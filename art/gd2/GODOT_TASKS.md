# Việc lập trình còn lại để dùng ảnh GĐ2 đợt A (cập nhật 2026-11-06, sau commit 30fc367)

Người đọc: agent lập trình (Godot client + server Rust).
- Ảnh đã nằm ở `client/assets/sprites/` (1x). Meta đã gộp vào `client/assets/sprites/sprites.json` (738 mục, 1 dòng/mục).
- Meta từng nhánh: `art/gd2/<nhánh>/sprites_entries.json`. Ảnh duyệt: `art/gd2/tonghop/preview_vung{1,2,3}.png`.
- Phần art không sửa .gd/.rs.

**Đã có từ commit 30fc367 (không làm lại):**
- 15 quái vùng 1 bổ sung + vùng 2 (server `data/gd2.rs`).
- mapgen v2 với 5 biome vùng 2; decal lấy theo tiền tố `decal_<biome>_`; tường/cổng theo `wall_skin`.
- NPC vùng 2, tinh anh phóng 1,2×, `boss_<mã>`, Trạm dịch.
- Đạn quái `fx_mon_mui_ten` / `fx_mon_bua_bay` / `fx_mon_set` / `fx_mon_gio_cat`.
- Rương `ruong_p{n}`, vật phẩm `mat_ran` / `huyet_hac_ho` / `thuoc_giai_doc`.
- Trang bị P5/P6: gear_draw tự dùng ảnh `_p5` / `_p6` khi có.

## 0. Commit ảnh chưa track (làm trước)
- 35 PNG mới (`git status ?? client/assets/sprites`), danh sách ở `art/gd2/tonghop/files_moi.txt`.
- 101 PNG sửa (tông P5 mới, FIX56) và `sprites.json`.
- Trong 35 file mới có ảnh của 7 quái mà server đã khai báo nhưng repo chưa có hình: `mon_lon_rung`, `mon_gau_nau`, `mon_son_tac_dau_muc`, `mon_khan_vang_phu_thuy`, `mon_khan_vang_ky_binh`, `mon_truong_bao`, `mon_truong_luong`. Nếu chưa commit thì bản deploy sẽ không có hình các quái này.

## 1. Vùng 2: hiệu ứng chiêu chưa nối
Hiện server chỉ có đạn bay (`skill_fx`). Còn thiếu các kiểu chiêu sau:
- [ ] `fx_mon_bua_no`: nổ phép vùng của phù thuỷ / đạo sĩ (game tự vẽ vòng báo trước).
- [ ] `fx_mon_trieu_hoi`: Đạo sĩ / Trương Bảo gọi quỷ binh (spawn `quy_binh_phu_chu`).
- [ ] `fx_mon_dap_dat`: Trương Lương, hàng skill frame 4–5 (dậm đất, AoE quanh mình).
- [ ] `fx_mon_doc_hit` + `fx_mon_doc`: rắn đầm lầy cắn → độc theo thời gian (đám độc 12 frame).
- [ ] Hàng `skill` của tinh anh: kiểm tra mon_* có `rows.skill` thì phát anim skill khi dùng chiêu (đang chắc chắn cho boss).
- [ ] Kỵ binh HR `mon_khan_vang_ky_binh` (ô 160×128, pivot (80,120) lấy từ meta): kiểm tra vẽ đúng ô và mở rộng hitbox.
- [ ] Phase boss Trương Giác dưới 50% máu: hàng skill frame 5 → `fx_mon_set` tại mục tiêu.

## 2. Vùng 3: chưa làm gì (ảnh đã đủ)
Theo `docs/KICH_BAN_NHIEM_VU.md` vùng 3 và `docs/KE_HOACH_GD2.md` §2.

**Quái** (thêm vào `data/gd2.rs`; side vẽ hướng phải):

| Mã | Ghi chú |
|---|---|
| `tay_luong_binh` | cận chiến |
| `no_thu_ho_lao` | tầm xa, đạn `fx_mon_no` (64×16) |
| `hoan_quan` | tầm xa, ném `fx_mon_doc_binh`, vùng độc `fx_mon_doc` |
| `cho_san` | Q2 |
| `thich_khach` | ẩn/hiện `fx_mon_khoi`, ném `fx_mon_phi_tieu` |
| `thiet_ve_dong_gia` | |
| `tay_luong_ky` | kỵ binh HR 160×128, tinh anh nếu có `rows.skill` |
| `hoa_hung` | tinh anh, hàng skill |
| `ly_giac` | tinh anh, hàng skill |

- Đạn lửa / nổ cho map Lạc Dương cháy: `fx_mon_lua_nem`, `fx_mon_lua_no`.

**Boss Lữ Bố** `boss_lu_bo`:
- Ô 256, người và Xích Thố liền một sheet, 2048×1536, có hàng skill.
- Skill frame 5: quét kích xung phong, dùng `fx_hoanh_tao`.
- Attack frame 4: `fx_slash`.
- Phase dưới 50% máu.

**NPC** (ô 128, idle 4 + talk 4 như `npc_luu_bi`):
- `npc_tao_thao`, `npc_vien_thieu`, `npc_cong_ton_toan`, `npc_ton_kien`.
- Vùng 2 đã có `npc_lu_thuc`, `npc_dong_trac`, `npc_quan_y`, `npc_tram_dich`.
- `prop_xe_tu` + `prop_xe_tu_anim` (256, pivot (128,247)): kiểm tra đã đặt đúng chỗ Lư Thực (code đã có nhánh "xe tù = prop").

**Map**: mapgen v3 cho 5 biome. Terrain có sẵn `terrain_<biome>`; decal `decal_<biome>_*` sẽ tự nhận theo tiền tố khi biome có trong danh sách.

| Biome | Prop |
|---|---|
| `allied_camp` | `prop_allied_command_tent`, `prop_allied_tent_{red,blue,white}`, `prop_allied_weapon_rack`, `prop_supply_stack`, `prop_war_drum`, cờ 5 họ `prop_banner_{tao,vien,ton,cong_ton,luu}` (+`_anim`) |
| `sishui_road` | `prop_sishui_reeds`, `prop_boulders`, `prop_cart_wreck`, `prop_stele` |
| `luoyang_burning` | `prop_burnt_house_1/2`, `prop_burnt_cart`, `prop_blaze`, `prop_blaze_big`, `prop_smoke` (+`_anim`), `prop_rubble` |
| `ruined_palace` | `prop_pillar_broken`, `prop_pillar_fallen`, `prop_bronze_ding`, `prop_palace_well` (+`_anim` giếng ngũ sắc) |
| `hulao` | `prop_hulao_gate` (512), `prop_hulao_wall` (lặp ngang 384), `prop_hulao_wall_corner`, `prop_hulao_cliff` |

- Tên cuối cùng và kích thước: xem `art/gd2/map_v3/sprites_entries.json`.
- Tường Hổ Lao CHƯA có bản dọc `_v`: chỉ dựng tường ngang + góc, hoặc báo art để vẽ.

**Vật phẩm**: `icon_the_ho_tich` (vật phẩm nhiệm vụ vùng 3).

## 3. Chưa dùng ở đâu
- [ ] `icon_manh_than_binh`: mảnh thần binh, 1 mẫu trung tính; game modulate màu theo độ hiếm. Cần item và nguồn rơi.

## 4. Cần quyết (AD, không chặn code)
- Màu độc chưa có trong STYLE_GUIDE §6: fx độc đang dùng tím #5A2E8F và xanh #7EE07E.
- Lữ Bố: lông trĩ dày, ngựa bị che ở hướng down/up. Còn 24 credit để sửa nếu cần; tên file giữ nguyên nên code không phải đổi.
