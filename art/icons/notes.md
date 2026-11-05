# Icon vật phẩm và icon kỹ năng — Đợt 2, nhánh F (2026-11-05)

**Kết quả:** 40/40 icon vật phẩm (64×64) + 15/15 icon kỹ năng (96×96), đã chép bản 1x vào `client/assets/sprites/`
(client tải `icon_<id>` / `skill_<id>` qua `SpriteSheets.tex()` với `DIR = res://assets/sprites/` — đúng thư mục đó).

## Quyết định từ code client

- **Icon vật phẩm KHÔNG có khung độ hiếm.** `client/scripts/ui/item_slot.gd` tự vẽ: nền gỗ, icon thụt 6 px
  (`r.grow(-6)`), rồi viền màu độ hiếm 2 px (`r.grow(-3)`, màu `G.item_color(id)` = cột `color` trong `server/src/data.rs`).
  Nếu icon cũng có khung thì bị viền đôi. Icon chỉ là vật thể + viền ngoài `#2A1A12`, nền trong suốt.
  Độ hiếm ghi trong bảng dưới chỉ để đối chiếu (lấy từ `data.rs`, khớp §6). Ví dụ `huyet_ngoc` viền Sử thi do client vẽ.
- **Icon kỹ năng là đĩa tròn, góc trong suốt.** `touch_button.gd` vẽ nút tròn (viền vàng + vòng accent) và vẽ icon
  vào ô vuông cạnh 1,56·r — góc vuông sẽ lòi ra ngoài nút, nên icon là đĩa tròn đường kính 96. `skill_panel.gd` vẽ icon
  72×72 trên hàng bảng (đĩa tròn cũng hợp). Đĩa: viền `#2A1A12`, vành màu chính của nguyên tố, lòng màu tối,
  mảng sáng trên-trái (tông sáng §5 của màu tối) → cel 2 tông, sáng từ trên-trái.

## Đối chiếu id với tài liệu

- `YEU_CAU_SPRITE.md` §7 và `server/src/data.rs` **khớp hoàn toàn** (40 item, cùng mã). Kỹ năng: 15 id trong `data.rs`
  (`c_basic…k_4`) khớp tên/hiệu ứng ở §5.
- Khác biệt duy nhất: `client/scripts/fake_data.gd` (dữ liệu chạy offline) có item `binh_hp_pct` "Linh Đan" — không có trên
  server và không có trong §7 → **không làm icon**; ô đó vẫn vẽ chữ tắt như cũ. Cần quyết: bỏ khỏi fake_data hay đổi thành
  `dan_linh_chi`.
- `c_4` Bá Vương Nộ: `data.rs` để màu `#FFE2B0` (vật lý) → đĩa màu "Chém"; biểu tượng là nắm đấm giáp đỏ đập đất (VFX §5 là
  sóng chấn động đỏ). `m_basic` Phù Chú: màu data `#FFD34D` → đĩa "Buff vàng".

## Bảng icon vật phẩm

| id | file | độ hiếm | nguồn (tờ / ô) |
|---|---|---|---|
| `binh_hp` | `icon_binh_hp.png` | Thường `#E8E4D8` | `items_a_v1.png` (0, 0, 256, 256) |
| `binh_hp2` | `icon_binh_hp2.png` | Tốt `#5FC95F` | `items_a_v1.png` (256, 0, 512, 256) |
| `binh_mp` | `icon_binh_mp.png` | Thường `#E8E4D8` | `items_a_v1.png` (512, 0, 768, 256) |
| `kiem_go` | `icon_kiem_go.png` | Thường `#E8E4D8` | `items_a_v1.png` (768, 0, 1024, 256) |
| `dao_sat` | `icon_dao_sat.png` | Thường `#E8E4D8` | `items_a_v1.png` (0, 256, 256, 512) |
| `quat_long` | `icon_quat_long.png` | Thường `#E8E4D8` | `items_a_v1.png` (256, 256, 512, 512) |
| `cung_go` | `icon_cung_go.png` | Thường `#E8E4D8` | `items_a_v1.png` (512, 256, 768, 512) |
| `dao_tinh_cuong` | `icon_dao_tinh_cuong.png` | Hiếm `#4AA3FF` | `items_a_v1.png` (768, 256, 1024, 512) |
| `quat_bat_quai` | `icon_quat_bat_quai.png` | Hiếm `#4AA3FF` | `items_a_v1.png` (0, 512, 256, 768) |
| `cung_truc` | `icon_cung_truc.png` | Hiếm `#4AA3FF` | `items_a_v1.png` (256, 512, 512, 768) |
| `thanh_long_dao` | `icon_thanh_long_dao.png` | Sử thi `#B36BFF` | `items_a_v1.png` (512, 512, 768, 768) |
| `vu_phien` | `icon_vu_phien.png` | Sử thi `#B36BFF` | `items_a_v1.png` (768, 512, 1024, 768) |
| `ban_vuong_cung` | `icon_ban_vuong_cung.png` | Sử thi `#B36BFF` | `items_a_v1.png` (0, 768, 256, 1024) |
| `ao_vai` | `icon_ao_vai.png` | Thường `#E8E4D8` | `items_a_v1.png` (256, 768, 512, 1024) |
| `ao_giap_da` | `icon_ao_giap_da.png` | Tốt `#5FC95F` | `items_a_v1.png` (512, 768, 768, 1024) |
| `giap_sat` | `icon_giap_sat.png` | Hiếm `#4AA3FF` | `items_a_v1.png` (768, 768, 1024, 1024) |
| `mu_vai` | `icon_mu_vai.png` | Thường `#E8E4D8` | `items_b_v1.png` (0, 0, 256, 256) |
| `mu_sat` | `icon_mu_sat.png` | Tốt `#5FC95F` | `items_b_v1.png` (256, 0, 512, 256) |
| `giay_vai` | `icon_giay_vai.png` | Thường `#E8E4D8` | `items_b_v1.png` (512, 0, 768, 256) |
| `giay_da` | `icon_giay_da.png` | Tốt `#5FC95F` | `items_b_v1.png` (768, 0, 1024, 256) |
| `nhan_dong` | `icon_nhan_dong.png` | Tốt `#5FC95F` | `items_b_v1.png` (0, 256, 256, 512) |
| `nhan_ngoc` | `icon_nhan_ngoc.png` | Hiếm `#4AA3FF` | `items_b_v1.png` (256, 256, 512, 512) |
| `quang_sat` | `icon_quang_sat.png` | Thường `#E8E4D8` | `items_b_v1.png` (512, 256, 768, 512) |
| `quang_dong` | `icon_quang_dong.png` | Thường `#E8E4D8` | `items_b_v1.png` (768, 256, 1024, 512) |
| `go` | `icon_go.png` | Thường `#E8E4D8` | `items_b_v1.png` (0, 512, 256, 768) |
| `thao_duoc` | `icon_thao_duoc.png` | Thường `#E8E4D8` | `items_b_v1.png` (256, 512, 512, 768) |
| `da_thu` | `icon_da_thu.png` | Thường `#E8E4D8` | `items_b_v1.png` (512, 512, 768, 768) |
| `nanh_soi` | `icon_nanh_soi.png` | Tốt `#5FC95F` | `items_b_v1.png` (768, 512, 1024, 768) |
| `da_cuong_hoa` | `icon_da_cuong_hoa.png` | Hiếm `#4AA3FF` | `items_b_v1.png` (0, 768, 256, 1024) |
| `khan_vang` | `icon_khan_vang.png` | Thường `#E8E4D8` | `items_b_v1.png` (256, 768, 512, 1024) |
| `dan_linh_chi` | `icon_dan_linh_chi.png` | Hiếm `#4AA3FF` | `items_b_v1.png` (512, 768, 768, 1024) |
| `go_co_thu` | `icon_go_co_thu.png` | Hiếm `#4AA3FF` | `items_c_v1.png` (0, 0, 280, 240) |
| `ngoc_bich` | `icon_ngoc_bich.png` | Hiếm `#4AA3FF` | `items_c_v1.png` (290, 0, 490, 240) |
| `huyen_thiet` | `icon_huyen_thiet.png` | Hiếm `#4AA3FF` | `items_c_v1.png` (510, 0, 760, 240) |
| `linh_chi` | `icon_linh_chi.png` | Hiếm `#4AA3FF` | `items_c_v1.png` (0, 260, 260, 490) |
| `da_cuong_hoa_cao` | `icon_da_cuong_hoa_cao.png` | Hiếm `#4AA3FF` | `fix_d_v1.png` (512, 0, 1024, 512) |
| `huyet_ngoc` | `icon_huyet_ngoc.png` | Sử thi `#B36BFF` | `fix_d_v1.png` (0, 0, 512, 512) |
| `ngua_nau` | `icon_ngua_nau.png` | Tốt `#5FC95F` | `items_c_v1.png` (0, 770, 260, 1000) |
| `ngua_o` | `icon_ngua_o.png` | Hiếm `#4AA3FF` | `items_c_v1.png` (510, 770, 770, 1000) |
| `xich_tho` | `icon_xich_tho.png` | Huyền thoại `#FF9A2E` | `items_c_v1.png` (770, 770, 1024, 1000) |

## Bảng icon kỹ năng (c = Mãnh Tướng, m = Quân Sư, k = Thần Xạ)

| id | tên | file | nguyên tố (lõi · chính · tối) | nguồn |
|---|---|---|---|---|
| `c_basic` | Chém | `skill_c_basic.png` | Chém `#FFFFFF · #FFE2B0 · #C9873A` | `skills_v1.png` (0, 0, 256, 256) |
| `c_1` | Hoành Tảo Thiên Quân | `skill_c_1.png` | Chém `#FFFFFF · #FFE2B0 · #C9873A` | `skills_v1.png` (256, 0, 512, 256) |
| `c_2` | Đột Kích | `skill_c_2.png` | Chém `#FFFFFF · #FFE2B0 · #C9873A` | `skills_v1.png` (768, 0, 1024, 256) |
| `c_3` | Thiết Bích | `skill_c_3.png` | Buff vàng `#FFF6C8 · #FFD34D · #C9873A` | `fix_d_v1.png` (512, 512, 1024, 1024) |
| `c_4` | Bá Vương Nộ | `skill_c_4.png` | Chém `#FFFFFF · #FFE2B0 · #C9873A` | `fix_d_v1.png` (0, 512, 512, 1024) |
| `m_basic` | Phù Chú | `skill_m_basic.png` | Buff vàng `#FFF6C8 · #FFD34D · #C9873A` | `skills_v1.png` (256, 256, 512, 512) |
| `m_1` | Hỏa Kế | `skill_m_1.png` | Lửa `#FFF1B0 · #FF7A2A · #B8321A` | `skills_v1.png` (512, 256, 768, 512) |
| `m_2` | Lôi Kích | `skill_m_2.png` | Sét `#FFFFFF · #8FD3FF · #3A6EA5` | `skills_v1.png` (768, 256, 1024, 512) |
| `m_3` | Hồi Xuân | `skill_m_3.png` | Hồi máu `#F0FFE0 · #7EE07E · #2E8B57` | `skills_v1.png` (0, 512, 256, 768) |
| `m_4` | Bát Trận Đồ (chỉ 8 quẻ, lõi sáng — bỏ thái cực) | `skill_m_4.png` | Trận pháp `#F4E6FF · #B36BFF · #5A2E8F` | `skills_v1.png` (256, 512, 512, 768) |
| `k_basic` | Bắn Tên | `skill_k_basic.png` | Tên, gió `#E8FFFF · #6FE3FF · #2A8FA8` | `skills_v1.png` tách 1 mũi tên từ ô Tiễn Vũ, xoay 135° |
| `k_1` | Liên Tiễn | `skill_k_1.png` | Tên, gió `#E8FFFF · #6FE3FF · #2A8FA8` | `skills_v1.png` (768, 512, 1024, 768) |
| `k_2` | Tiễn Vũ | `skill_k_2.png` | Tên, gió `#E8FFFF · #6FE3FF · #2A8FA8` | `skills_v1.png` (0, 768, 256, 1024) |
| `k_3` | Ưng Nhãn | `skill_k_3.png` | Tên, gió `#E8FFFF · #6FE3FF · #2A8FA8` | `skills_v1.png` (256, 768, 512, 1024) |
| `k_4` | Xuyên Vân Tiễn | `skill_k_4.png` | Tên, gió `#E8FFFF · #6FE3FF · #2A8FA8` | `skills_v1.png` (512, 768, 768, 1024) |

## Cách làm

1. 5 lần gọi Meshy `nano-banana` (image-to-image), mỗi lần một tờ lưới vật thể rời trên nền magenta:
   | Tờ | Nội dung | Ảnh tham chiếu | Task id |
   |---|---|---|---|
   | `source/raw/items_a_v1.png` (4×4) | thuốc, vũ khí, giáp | `buoc1/.../hero_chien_nam_v2_armorfix.png`, `buoc2/work/rgba/guandao_v1.png` | `01a1aae4-9222-747d-a564-de27df0e13a1` |
   | `source/raw/items_b_v1.png` (4×4) | mũ, giày, nhẫn, nguyên liệu, Khăn Vàng, Linh Chi Đan (ô 16 túi da: thừa, không dùng) | items_a + hero | `01a1aae6-26fc-72cb-9654-1395daaf75d8` |
   | `source/raw/items_c_v1.png` (3×3, AI xếp lệch) | nguyên liệu quý, 3 đầu ngựa | items_a + hero | `01a1aae6-2706-735f-bd86-b557fb19f44c` |
   | `source/raw/skills_v1.png` (4×4) | biểu tượng kỹ năng | items_a + hero | `01a1aae6-2703-73d2-9d87-b3a88520ec59` |
   | `source/raw/fix_d_v1.png` (2×2) | làm lại: Huyết Ngọc (tờ c vẽ thành giọt máu), Đá Cường Hóa Cao Cấp (tờ c có chữ Hán), nắm đấm `c_4`, khiên vàng sạch `c_3` | items_c + skills | `01a1aae7-9371-72bb-a3fb-c1022460ccc8` |
   Prompt: `source/prompts/*.txt`.
2. `make_icons.py`: cắt từng ô → `process_sprite.remove_background` (xoá magenta + khử viền hồng) → bỏ mảnh ô bên cạnh
   chạm mép vùng cắt → thu vừa 112 px trong ô @2x 128 → viền ngoài 2 px @2x → mép sắc → ép màu bảng §6 → thu về 64.
   Kỹ năng: biểu tượng vừa 124 px trong @2x 192, viền ngoài 3 px, đặt trên đĩa nguyên tố vẽ bằng script → 96.
   `m_4` Bát Trận Đồ (theo góp ý art director): xoá thái cực âm dương ở giữa (biểu tượng đời Tống, lệch bối cảnh Hán),
   thay bằng lõi sáng trơn vẽ bằng script (viền #2A1A12, tím tối #5A2E8F, quầng #B36BFF, lõi #F4E6FF); giữ 8 quẻ và đĩa tím.
   0 credit (`plain_center()` trong `make_icons.py`).
   `k_basic` không tạo riêng: tách 1 mũi tên từ ô Tiễn Vũ, xoay 135° (0 credit).
3. `preview.py`: contact sheet; `check_icons.py`: kiểm tra.
   Chạy lại: `uv run --python 3.12 --with pillow --with numpy --with scipy python art/icons/make_icons.py` (rồi preview/check).
   Bản @2x để trong `out/items`, `out/skills` (không chép vào client).

## Kiểm tra (`check_icons.py`)

- Đủ danh sách: 40/40 item theo `data.rs` (thiếu 0, thừa 0); 15/15 kỹ năng (thiếu 0).
- Kích thước sai: 0 (64×64 / 96×96).
- Điểm ảnh ngoài bảng §6 (+ tông bóng/sáng §5): 0.
- Điểm ảnh magenta (R,B > 200, G < 90): 0. Đốm rời < 12 px: 0.
- Contact sheet: `preview/items_100.png`, `preview/items_50.png` (giả lập ô item_slot có viền độ hiếm),
  `preview/skills_100.png`, `preview/skills_50.png`. Ở 50% vẫn nhận ra từng món; vũ khí cán dài (`dao_sat`, `cung_go`)
  mảnh hơn các món khác nhưng vẫn đọc được.

## Credit

5 lần gọi × 3 = **15 credit** (ngân sách ≤ 30). Số dư lúc xong: 282 (trường `credits_spent` trong .json bị lẫn agent khác).

## Việc còn mở

- `binh_hp_pct` trong `fake_data.gd` (xem trên).
- Đĩa 4 kỹ năng Mãnh Tướng cùng màu "Chém" (vàng đồng) — phân biệt bằng hình; `c_basic` và `c_1` khá giống nhau ở 50%
  (đều là đao + vệt cong; `c_1` có vệt đỏ vòng tròn). Nếu cần rõ hơn: làm lại `c_1` thành vòng xoáy kín quanh thân.
- Khi có sprite thú cưỡi / điểm khai thác chính thức, có thể so lại màu đầu ngựa / quặng cho khớp.
