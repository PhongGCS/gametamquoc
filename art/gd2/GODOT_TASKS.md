# Việc lập trình còn lại để dùng ảnh GĐ2 (cập nhật 2026-11-06, sau đợt C vùng 6 + 7)

Người đọc: agent lập trình (Godot client + server Rust).
- Ảnh 1x đã ở `client/assets/sprites/`. Meta đã gộp vào `sprites.json` (1212 mục).
- Danh sách 220 file đợt C: `art/gd2/tonghop_c/files_moi.txt`.
- Ảnh duyệt: `art/gd2/tonghop_c/preview_vung{6,7}.png`.
- Bảng biome/prop chi tiết: `art/gd2/map_v6{,b}/notes.md`, `art/gd2/map_v7{,b}/notes.md`.
- Vùng 1–5 đã nối xong (commit 4ad5e6bc). Dưới đây chỉ là phần còn lại.

## 0. Commit ảnh
- Phần lớn ảnh vùng 6 đã lọt vào commit `ff1036da` ("Đạo tràng nginx").
- Còn phải commit:
  - 110 PNG chưa track (vùng 6 hỏa thuyền + toàn bộ vùng 7);
  - 5 PNG đã sửa: `boss_tao_thao_side`, `mon_cung_thu_chien_thuyen_{down,up}`, `npc_gia_cat_luong_down` (khăn lượn), `npc_trieu_van_down` (thương 1 mũi);
  - `sprites.json`.

## 1. Hiệu ứng (fx.gd / server)
- [ ] `fx_mon_hoa_thuyen_no`: thêm vào `FX_MIX`. Vẽ ADD trên nền nước bị bạc trắng.
  - Ô 192, 12 frame, neo thân thuyền.
  - Hỏa thuyền cảm tử tự nổ: phát khi chết (die frame 1); attack frame 4 là lao tới châm lửa.
- [ ] `fx_mon_thuy_long_cot`: phép nước vùng của giao long, attack frame 4, tại điểm đích.
  - Ô 192, 12 frame, không lặp, neo chân điểm đích. ADD hay MIX đều được.
- [ ] `fx_mon_khoi`: vẫn chưa dùng ở đâu. Gán cho phục binh Định Quân Sơn `phuc_binh_dinh_quan` ẩn/hiện (và thích khách vùng 3 nếu chưa có).

## 2. Vùng 6 — Kinh Châu, Xích Bích (cấp 120–150)
Theo `docs/KICH_BAN_NHIEM_VU.md`, mục Vùng 6.

### Quái

| Mã | Ghi chú |
|---|---|
| `thanh_chau_binh` | |
| `thuy_quan_kinh_chau` | |
| `thiet_lien_binh` | |
| `cung_thu_chien_thuyen` | Tầm xa, bắn frame 4 → `fx_mon_mui_ten`. Rơi `mui_ten_tao`. |
| `giao_long` | Rig S phóng to. Phép nước vùng `fx_mon_thuy_long_cot`. |
| `hoa_thuyen_cam_tu` | Tự nổ, xem mục 1. |
| `ho_bao_ky` | HR 160×128. |
| `ha_hau_don` | Tinh anh, skill xung phong. |
| `hua_chu` | Tinh anh, skill đập đất trúng frame 4. |

### Boss `boss_tao_thao`
- Ô 256, 6 hàng.
- Skill "phát lệnh": frame 5.
- Attack trúng frame 4.

### NPC (ô 128, idle 4 + talk 4)
- `npc_gia_cat_luong`, `npc_trieu_van`, `npc_tu_thu`, `npc_dong_tu_long_trung`, `npc_bang_thong` (dùng lại ở vùng 7).
  - `npc_trieu_van` là Triệu Vân bế A Đẩu. Quest q6_06 gọi mã `trieu_van_truong_ban` → nối sang sprite `npc_trieu_van`.
- `prop_that_tinh_dan` (512, pivot 256,504) + `_anim` (4 frame, 6 fps): dùng như NPC ở Xích Bích.

### Map: 5 biome
- **`xinye`**: thành chính, `wall_skin = "xinye"`. Tường + cổng 新野. Prop `prop_xinye_{house,well,stall,jars,haystack,fence}`.
- **`bowang`**: `prop_bowang_{reeds,reeds_small,tree_burnt,rocks,cliff (512, nối ngang)}`, `prop_bowang_reeds_burning` + `_anim` (6 frame, 8 fps).
- **`changban`**: `prop_changban_{bridge (512),willow,mound,cart,bundles,basket}`.
  - `prop_changban_bridge_broken`: cùng ô/pivot với cầu nguyên → thay tại chỗ sau q6_07 (Trương Phi phá cầu).
- **`jiangling`**: terrain bờ + `terrain_jiangling_river`. Prop `prop_jiangling_{watergate,stakes,warship(+_anim),boat(+_anim),store,tower,banner(+_anim)}`.
- **`chibi`**: terrain bờ đá + `terrain_chibi_river`. Prop:
  - `prop_chibi_{cliff (512, 赤壁),chained_ships,chained_ships_burning(+_anim),fire_boat,fire_boat_burning(+_anim),smoke(+_anim),wreck,debris,chain}`.
  - Gợi ý: đổi thuyền nguyên → bản cháy theo tiến độ nhiệm vụ gió Đông.

### Vật phẩm
`mui_ten_tao`: icon đã có.

## 3. Vùng 7 — Ích Châu, Hán Trung (cấp 150–180)
Theo `docs/KICH_BAN_NHIEM_VU.md`, mục Vùng 7.

### Quái

| Mã | Ghi chú |
|---|---|
| `ich_chau_binh` | |
| `no_thu_lac_thanh` | Tầm xa → `fx_mon_no`. |
| `bao_den_ba_thuc` | Q2. |
| `tran_gam_thuc_son` | Rig S. Rơi `da_tran_gam`. |
| `nguy_binh_han_trung` | |
| `phuc_binh_dinh_quan` | Ẩn thân `fx_mon_khoi`. |
| `ho_ve_quan` | |
| `truong_nhiem` | Tinh anh cung. Skill mưa tên bắn frame 4 và 6. |
| `ha_hau_uyen` | **Kỵ binh HR TINH ANH đầu tiên:** sheet 1280×768, ô 160×128, `rows` có skill [5,8] (xung phong chém, trúng frame 6). Kiểm client: mon_* có cell 160 vẫn phát hàng skill và phóng 1,2×. |

### Boss `boss_tao_thao_han_trung`
- Đổi màu từ `boss_tao_thao`: áo choàng tím Ngụy, giáp tối.
- Cùng frame chiêu, cùng ô/pivot.

### NPC
`npc_hoang_trung`, `npc_phap_chinh`, `npc_su_gia_luu_chuong`. Bàng Thống và Gia Cát Lượng dùng lại.

### Map: 5 biome
- **`jiameng`**: doanh trại trên đèo, khu NPC. `prop_jiameng_{gate (512, 葭萌關),command_tent (384),tent,weapon_rack,palisade,drum,supplies,cliff (512),banner(+_anim)}`.
- **`luofeng`**: `prop_luofeng_{tree,rocks,bush,white_horse (256, ngựa trắng ngã),torn_banner}`.
- **`bashu`**: `prop_bashu_{ancient_tree (256),bamboo,vines,stream,boulders,fern,cliff (512),mist(+_anim, 6 frame)}`.
- **`dingjun`**: `prop_dingjun_{peak (512),tent,drum,boulders,rampart,pine,rock,banner_wei(+_anim),banner_xiahou(+_anim)}`.
- **`hanzhong`**: thành Ngụy, `wall_skin = "hanzhong"`. Tường + cổng 漢中. Prop `prop_hanzhong_{yamen (384),granary (384),weapon_rack,censer,cart,crates,banner_wei(+_anim)}`.

### Vật phẩm
`da_tran_gam`: icon đã có.

### Danh hiệu (tùy chọn)
`ui_title_anh_hung_tam_quoc`: 132×26, pivot (66,13), chữ 三國英雄. Hiện dưới tên người chơi sau khi xong vùng 7, vẽ blend thường.

## 4. Ghi chú kỹ thuật
- Bộ tường `xinye` / `hanzhong` giữ hình học GĐ1, đáy ở y=376, giống `guangzong` / `xuzhou` / `ye`.
- Cờ có `_anim`: 4 frame 1024×256, 8 fps; khói/sương/lửa: 6–8 frame.

## 5. Bộ skill hero v2 (VFX + icon mới, 2026-11-06) — ĐÃ NỐI XONG
- Ảnh: 14 `fx_*` + 14 `skill_*` (icon) thay tại chỗ; meta trong `sprites.json`. Nguồn và preview ở `art/vfx2/`.
- Hệ: **Mãnh Tướng = Lửa (Hỏa Long)**, **Quân Sư = Băng (Băng Long)**, **Cung Thủ = lục ánh vàng**.
- [x] Đổi tên, mô tả, màu 12 chiêu + `m_basic` "Băng Châm" (`server/src/data.rs`, `client/scripts/fake_data.gd`, `audio.json` desc).
- [x] `fx.gd`:
  - mọi fx hero v2 vẽ blend thường ở lớp trên nhân vật (FX_MIX), vì cộng sáng làm bạc trắng trên cỏ;
  - FX_NORMAL chỉ còn `fx_boss_slam`;
  - hiệu ứng lặp (hộ thể, ảnh bộ) mờ dần khi hết;
  - tia trúng đích đạn băng/cung theo màu hệ;
  - màu procedural dự phòng theo hệ (`Pal.FX_ICE`, `Pal.FX_JADE` mới).
- [x] Bỏ `fx_loi_kich` khỏi `FX_CELL_W`.
- [ ] (Tùy chọn) Trễ số sát thương cho khớp lúc chạm:
  - `fx_loi_kich` ≈ 0,31 s;
  - `fx_tien_vu` 0,17–0,5 s;
  - `fx_dot_kich` ≈ 0,19 s.
- [ ] (Tùy chọn) `fx_slash` dùng chung với đòn quái nên chưa đổi; muốn chém lửa riêng thì thêm `fx_slash_chien`.
- [x] (v3) c_2 Hỏa Long Xuất Hải đổi từ lướt (`dash`) sang đánh xa (`single`, tầm 320). k_4 nhiều pha.
  - Client `fx.gd` có `FX_CHAIN`: tụ lực → đạn bay vòng cung (`arcproj`, xoay theo hướng, 2 bóng mờ, `lead` để mõm chạm đích) → nổ tại chân mục tiêu.
  - Ảnh: `fx_hoa_long_{tu,bay,no}`, `fx_thien_tien_{tu,no}`, `fx_xuyen_van` mới (`art/vfx2/{chien,cung}_v3/`). `fx_dot_kich` không còn dùng.
- [ ] (Tùy chọn) Số sát thương của c_2 / k_4 hiện ra ngay khi bấm, trước lúc rồng/tên chạm đích khoảng 0,4–0,7 s. Nên trễ cho khớp.
- [x] (v4) Mãnh Tướng bỏ rồng: c_1 Cuồng Phong Trảm (`fx_hoanh_tao`), c_2 Trảm Kích (đao khí lửa bay thẳng: `fx_tram_kich_{tu,bay,no}`), c_3 Chiến Thần Giáng Lâm (`fx_thiet_bich`), icon `skill_c_1..3` mới. Ảnh `fx_hoa_long_*` không còn dùng.
