# Việc lập trình còn lại để dùng ảnh GĐ2 (cập nhật 2026-11-06, sau đợt B vùng 4 + 5)

Người đọc: agent lập trình (Godot client + server Rust).
- Ảnh 1x đã nằm ở `client/assets/sprites/`. Meta đã gộp vào `sprites.json` (972 mục).
- Danh sách 203 file mới của đợt B: `art/gd2/tonghop_b/files_moi.txt`.
- Ảnh duyệt: `art/gd2/tonghop_b/preview_vung{4,5}.png`.
- Bảng biome / prop chi tiết nằm trong `art/gd2/map_v4{,b}/notes.md` và `art/gd2/map_v5{,b}/notes.md`.

Vùng 1–3 đã nối xong (commit 30fc367, a6e90d3). Các mục dưới đây chỉ là việc còn lại.

## 0. Commit ảnh
- Commit 203 PNG mới chưa track, `sprites.json` và 3 file sửa `boss_lu_bo_{down,side,up}.png`.
- Ảnh Lữ Bố mới (lông trĩ mảnh, ngựa lộ rõ ở down/up) giữ nguyên tên, ô, 6 hàng và pivot, nên code không đổi.

## 1. Hiệu ứng (fx.gd)
- [ ] `fx_mon_lao_moc` (96×24, 4 frame, đạn vật thể đặc, ảnh hướng phải → xoay theo hướng bay) phải vẽ blend thường. Thêm vào `FX_NORMAL` hoặc lớp `ground`; nếu vẽ ADD thì cây lao thành bóng ma vàng.
- [ ] `fx_mon_kim_phu_no` (ô 192, 12 frame, neo tại chân điểm đích): nổ vùng của phương sĩ Viên Thuật, attack frame 4. Vẽ ADD được, MIX đẹp hơn vì giữ viền tối.
- [ ] `fx_mon_hoi_mau` (ô 128, 12 frame, `loop: true`, tâm ô = chân mục tiêu): mưu sĩ Viên gia hồi máu đồng minh ở attack frame 4.
- [ ] `fx_mon_lua_nem`: có ảnh từ đợt A nhưng chưa dùng ở đâu. Gán cho `hoa_cong_o_sao`, ném ở frame 4.
- [ ] `fx_mon_khoi`: có ảnh từ đợt A nhưng chưa dùng. Dùng cho thích khách ẩn/hiện ở vùng 3.

## 2. Vùng 4 — Từ Châu, Hạ Phì (cấp 60–90): làm toàn bộ
Theo `docs/KICH_BAN_NHIEM_VU.md`, mục Vùng 4.

### Quái (`data/gd2.rs`)

| Mã | Ghi chú |
|---|---|
| `thuy_tac_hoai_ha` | Tầm xa, đạn `fx_mon_lao_moc`. |
| `ca_sau_song_hoai` | Thú Q2. Hướng down/up khi chết chỉ nằm bẹp. Chưa có tư thế nằm phục: nếu cần "phục dưới nước" thì game làm ẩn/hiện. |
| `dao_tac_mang_dang` | Nhanh. |
| `quan_vien_thuat` | Cận chiến. |
| `ham_tran_doanh` | Giáp nặng. |
| `phuong_si_vien_thuat` | Phép vùng `fx_mon_kim_phu_no`. |
| `tinh_chau_lang_ky` | Kỵ binh HR 160×128, rơi `vo_ruou`. |
| `cao_thuan` | Tinh anh, skill xung phong khiên: frame 6 là lúc húc. |
| `tran_cung` | Tinh anh, skill phép: giơ quạt rồi phẩy xuống. |

`ca_sau_song_hoai` rơi `rang_ca_sau`.

### Boss `boss_vien_thuat`
- Ô 256, 6 hàng.
- Skill "gọi cấm vệ": frame 5 = spawn lính cấm vệ. Có thể dùng `quan_vien_thuat` tô màu hoặc phóng to, chưa có sprite riêng.
- Attack trúng ở frame 4.

### NPC (ô 128, idle 4 + talk 4)
`npc_dao_khiem`, `npc_mi_truc`, `npc_tran_dang`. Lưu Bị, Trương Phi, Quan Vũ và Trạm dịch đã có.

### Map: mapgen cho 5 biome
- **`xuzhou`**: thành chính, `wall_skin = "xuzhou"`. Bộ tường ghép như `guangzong`: `prop_wall_xuzhou` / `_v` / `_corner` + `prop_gate_xuzhou`. Prop phố: `prop_xuzhou_{house,shop,stall_blue,stall_brown,well}`.
- **`huai_bank`**: `prop_huai_{jetty,boat(+_anim),fish_rack,fish_store,hut,reeds,fish_traps,mooring_post}`.
- **`mangdang`**: `prop_mangdang_{rocks,cave,spire,tent,palisade,loot,flag(+_anim)}`.
- **`hapi_flood`**: `prop_hapi_{sandbags,flooded_house(+_anim),dead_tree,boat_wreck(+_anim),wall_ruin}`.
  - Bao cát đặt nối ngang được, không liền mép.
  - `_anim` có 6 frame (1536×256), gợi ý 8 fps.
- **`shouchun_palace`**: `prop_shouchun_{throne (512),pillar,censer,screen,lantern,treasure,chests}`.
- Decal: mỗi biome có 4 cái `decal_<biome>_*`, tự nhận theo tiền tố khi biome có trong danh sách.

### Vật phẩm
`rang_ca_sau`, `vo_ruou`: icon đã có.

## 3. Vùng 5 — Quan Độ, Hà Bắc (cấp 90–120): làm toàn bộ
Theo `docs/KICH_BAN_NHIEM_VU.md`, mục Vùng 5.

### Quái

| Mã | Ghi chú |
|---|---|
| `ha_bac_kich_binh` | Cận chiến. |
| `tien_dang_no_thu` | Tầm xa, bắn loạt, đạn `fx_mon_no` (có sẵn). |
| `dai_kich_si` | Quét rộng. |
| `o_hoan_ky` | Kỵ binh HR 160×128, cung trên ngựa, đạn `fx_mon_mui_ten`. |
| `hoa_cong_o_sao` | Ném lửa `fx_mon_lua_nem`. |
| `muu_si_vien_gia` | Gọi quân + hồi máu `fx_mon_hoi_mau`. Rơi `binh_thu_vien_gia`. |
| `gau_tuyet` | Thú Q2. Rơi `long_gau_tuyet`. |
| `nhan_luong` | Tinh anh, skill chém xoáy. |
| `van_su` | Tinh anh, skill đâm xung phong. |

### Boss `boss_vien_thieu`
- Ô 256, 6 hàng, cùng thiết kế `npc_vien_thieu`.
- Skill "phát lệnh": frame 5.
- Attack trúng ở frame 4.

### NPC
`npc_truong_lieu`, `npc_hua_du`, `npc_tuan_du`. Tào Tháo và Quan Vũ đã có.

### Map: 5 biome
- **`guandu`**: doanh trại Tào, khu NPC. `prop_guandu_{command_tent (512),tent,weapon_rack,palisade,rampart (384),supply_cart,catapult,banner(+_anim)}`.
- **`baima`**: `prop_baima_{chariot_wreck (384),torn_banner,spears,rocks,dry_grass}`.
- **`yanjin`**: terrain bờ `terrain_yanjin` + nước sông Hoàng Hà `terrain_yanjin_river`. Prop `prop_yanjin_{pier (384),ferry(+_anim),mooring_post,hut,cargo}`.
- **`wuchao`**: `prop_wuchao_{granary,grain_stack,grain_stack_burning(+_anim),grain_stack_burnt,sacks,shelter,fence,smoke(+_anim)}`.
  - Gợi ý: đụn đang cháy chuyển sang `_burnt` sau nhiệm vụ q5_08.
  - Terrain có vết cháy dễ lộ chỗ lặp, nên rải decal dày hơn.
- **`ye_snow`**: thành Nghiệp, `wall_skin = "ye"`. Bộ tường `prop_wall_ye` / `_v` / `_corner` + `prop_gate_ye`. Prop `prop_ye_{pine,house,firewood,snow_rock,banner_vien_frozen}`.

### Vật phẩm
`binh_thu_vien_gia`, `long_gau_tuyet`: icon đã có.

## 4. Còn từ trước
- [ ] `icon_manh_than_binh`: chưa có item và nguồn rơi. Phần thưởng q4_11 / q5_11 "Mảnh Gia Cát Liên Nỏ / Bá Vương Cung" có thể dùng icon này, modulate theo độ hiếm.

## 5. Ghi chú kỹ thuật
- Tường `xuzhou` / `ye` giữ hình học bộ tường GĐ1. Đáy ở y=376 và tường dọc kín cả chiều cao, đúng như `guangzong`.
