# Anh Hùng Tam Quốc — Yêu cầu sprite và animation (Map 1)

Cốt truyện, nhân vật và bối cảnh: xem `COT_TRUYEN.md`.
**Style hình ảnh (bảng màu, tỉ lệ, viền, ánh sáng, prompt AI): xem `STYLE_GUIDE.md`. Bắt buộc theo.**

## Quy chuẩn chung

| Mục | Quy định |
|---|---|
| Phong cách | 2D, góc nhìn chéo từ trên xuống (3/4 top-down), chibi tỉ lệ đầu khoảng 1/3 thân. Màu tươi, viền đậm, dễ nhìn trên màn hình điện thoại. |
| Định dạng | PNG nền trong suốt, sprite sheet dạng lưới: **mỗi hàng là một animation, các frame xếp ngang**, ô đều nhau. |
| Gốc (pivot) | Điểm giữa bàn chân, nằm ở **giữa cạnh dưới mỗi ô, cách đáy 8px**. Mọi frame đều phải đặt đúng điểm này để nhân vật không bị giật. |
| Hướng | **3 hướng: xuống (down), lên (up), sang phải (side)**. Hướng trái do game tự lật ảnh sang phải. |
| Tốc độ | Thiết kế ở 10 khung hình/giây (đánh và thi triển: 12 khung hình/giây). |
| Bản gốc | Gửi kèm file gốc (Aseprite / PSD / Spine) để chỉnh sau này. |
| Đặt tên file | `loai_ten_huong.png`, ví dụ `hero_chien_nam_down.png`, `hero_muu_nu_side.png`, `mon_soi_xam_side.png` |

Số frame trong bảng dưới là mức tối thiểu. Làm nhiều frame hơn cũng được, miễn báo lại số frame của từng hàng.

## 1. Nhân vật người chơi (3 hệ × 2 giới tính = 6 nhân vật) — ô 128×128 px

Mỗi hệ có **nam** (`_nam`) và **nữ** (`_nu`). Mỗi nhân vật có 3 file theo 3 hướng (tổng cộng 18 file).
Hai giới tính trong cùng một hệ dùng **chung màu hệ, chung loại vũ khí và chung số frame**, chỉ khác dáng người, tóc và trang phục. Trong mỗi file, các hàng xếp đúng thứ tự sau:

| Hàng | Animation | Frame | Ghi chú |
|---|---|---|---|
| 1 | idle — đứng thở | 4 | lặp |
| 2 | walk — chạy | 6 | lặp |
| 3 | attack — đánh thường | 6 | frame 4 là lúc trúng đòn |
| 4 | cast — thi triển kỹ năng | 6 | giơ vũ khí, có thể phát sáng nhẹ |
| 5 | hurt — trúng đòn | 2 | |
| 6 | die — ngã xuống | 6 | giữ frame cuối |
| 7 | gather — đào, chặt | 4 | lặp, cầm cuốc |
| 8 | ride_idle — ngồi trên ngựa, đứng yên | 4 | chỉ vẽ người ngồi, không vẽ ngựa (xem mục 3) |
| 9 | ride_walk — ngồi trên ngựa, ngựa chạy | 6 | |

| Hệ | Mô tả ngoại hình |
|---|---|
| **Mãnh Tướng nam** (`hero_chien_nam`) | Giáp vảy đỏ sẫm, khăn quấn đầu, cầm đại đao cán dài. Dáng vạm vỡ. |
| **Mãnh Tướng nữ** (`hero_chien_nu`) | Giáp vảy đỏ sẫm gọn nhẹ, tóc đuôi ngựa cao buộc dải đỏ, cầm thương dài (hoặc đại đao nhỏ hơn). Dáng khỏe khoắn, ánh mắt dữ. Hình mẫu: Chúc Dung phu nhân. |
| **Quân Sư nam** (`hero_muu_nam`) | Áo dài trắng viền xanh, mũ khăn nho sinh, quạt lông vũ. Khi thi triển có phù chú vàng bay quanh. |
| **Quân Sư nữ** (`hero_muu_nu`) | Váy áo dài trắng ngà viền xanh lam, tóc búi cao cài trâm ngọc, quạt lông vũ. Dáng thanh thoát. Hình mẫu: Hoàng Nguyệt Anh. |
| **Thần Xạ nam** (`hero_cung_nam`) | Áo ngắn xanh lá, giáp da nhẹ, ống tên sau lưng, cung gỗ lớn. |
| **Thần Xạ nữ** (`hero_cung_nu`) | Áo ngắn xanh lá bó gọn, giáp da nhẹ, tóc tết dài, ống tên sau lưng, cung gỗ. Dáng nhanh nhẹn. Hình mẫu: Tôn Thượng Hương. |

Nhân vật nữ cũng là **chibi 2.5 đầu, cao 96 px**: trang phục là áo giáp hoặc áo cổ trang kín đáo, phù hợp mọi lứa tuổi.
Sự khác biệt giữa nam và nữ phải **nhìn ra được ngay ở 50% kích thước** (dựa vào kiểu tóc và dáng người).

## 2. Quái vật — ô 128×128 px (boss: 256×256 px)

Mỗi con có 3 hướng. Các hàng: idle (4) · walk (6) · attack (6) · hurt (2) · die (6).

| Mã | Tên | Cấp | Mô tả |
|---|---|---|---|
| `mon_tho_rung` | Thỏ Rừng | 1 | Thỏ nâu mập, quái hiền. Đòn đánh: húc đầu. Ô 96×96 cũng được. |
| `mon_soi_xam` | Sói Xám | 3 | Sói gầy lông xám, mắt vàng. Đòn đánh: vồ cắn. |
| `mon_son_tac` | Sơn Tặc | 5 | Thổ phỉ áo vải rách, khăn bịt mặt, cầm rìu ngắn. |
| `mon_khan_vang` | Lính Khăn Vàng | 8 | Nông dân khởi nghĩa, khăn vàng chít đầu, áo nâu, cầm giáo tre. |
| `boss_trinh_vien_chi` | **Trình Viễn Chí** (boss) | 12 | Tướng Khăn Vàng to lớn, giáp vàng đất, áo choàng vàng, cầm đại chùy. Thêm 1 hàng **skill — đập đất** (8 frame). Ô **256×256**. |

## 3. Thú cưỡi — ô 160×128 px

Mỗi con có 3 hướng. Các hàng: idle (4) · walk (6). Vẽ yên ngựa trống. Game đặt sprite người ngồi (hàng ride_*) chồng lên trên.
**Điểm yên ngựa** (nơi đặt hông người ngồi) phải nằm cố định ở **cùng một tọa độ** trong mọi frame. Ghi tọa độ này vào file ghi chú gửi kèm.

| Mã | Tên | Mô tả |
|---|---|---|
| `mount_ngua_nau` | Ngựa Nâu | Ngựa nâu thường, yên da. |
| `mount_ngua_o` | Ngựa Ô | Ngựa đen bóng, yên có viền bạc. |
| `mount_xich_tho` | **Xích Thố** | Ngựa đỏ rực, bờm như lửa, yên vàng. Có hiệu ứng tàn lửa nhẹ khi chạy. |

## 4. NPC — ô 128×128 px, chỉ hướng xuống

Các hàng: idle (4) · talk — nói, vung tay (4).

| Mã | NPC | Mô tả |
|---|---|---|
| `npc_luu_bi` | Lưu Bị | Áo xanh lục, mũ quan nhỏ, tai dài, đeo song kiếm. |
| `npc_truong_phi` | Trương Phi | Râu hùm, mặt đen, giáp đen, cầm xà mâu. |
| `npc_quan_vu` | Quan Vũ | Mặt đỏ, râu dài, áo xanh, cầm Thanh Long Đao. |
| `npc_tap_hoa` | Lão Trương (tạp hóa) | Ông già béo, tạp dề, cầm bàn tính. |
| `npc_tho_ren` | Thợ rèn Mã | Cởi trần, tạp dề da, cầm búa. |
| `npc_ma_phu` | Mã phu Tô Song | Áo ngắn, cầm roi ngựa. |
| `npc_thu_kho` | Thủ kho Lý | Áo quan lại xám, cầm chùm chìa khóa. |
| `npc_thuong_nhan` | Thương nhân Chân | Áo gấm tím, đội mũ thương nhân. |
| `npc_bang_hoi` | Quan bang hội | Võ quan, cầm cờ lệnh. |

## 5. Hiệu ứng kỹ năng (VFX) — sprite sheet 1 hàng, ô 192×192 px (trừ khi ghi khác)

| Mã | Kỹ năng | Frame | Mô tả |
|---|---|---|---|
| `fx_slash` | Chém (thường) | 5 | Vệt chém cong trắng |
| `fx_hoanh_tao` | Hoành Tảo Thiên Quân | 8 | Vòng chém tròn quanh thân, ô **256** |
| `fx_dot_kich` | Đột Kích | 6 | Vệt bụi lướt tới và tia va chạm |
| `fx_thiet_bich` | Thiết Bích | 8 | Khiên vàng bao quanh thân (lặp) |
| `fx_ba_vuong` | Bá Vương Nộ | 10 | Mặt đất nứt, sóng chấn động đỏ, ô **384** |
| `fx_phu_chu` | Phù Chú — đạn bay | 4 | Lá bùa vàng bay (lặp), ô **64** |
| `fx_hoa_ke` | Hỏa Kế | 10 | Cột lửa bùng lên rồi cháy trên đất, ô **256** |
| `fx_loi_kich` | Lôi Kích | 6 | Tia sét đánh dọc từ trên xuống, ô **128×256** |
| `fx_hoi_xuan` | Hồi Xuân | 8 | Lá xanh và ánh sáng bay lên |
| `fx_bat_tran` | Bát Trận Đồ | 12 | Đồ hình bát quái trên mặt đất, xoay, ô **384** |
| `fx_arrow` | Tên bay | 1 | Mũi tên, hướng sang phải (game tự xoay), ô **64×16** |
| `fx_lien_tien` | Liên Tiễn | 4 | Vệt 3 mũi tên sáng xanh |
| `fx_tien_vu` | Tiễn Vũ | 8 | Mưa tên cắm xuống một vùng, ô **256** |
| `fx_ung_nhan` | Ưng Nhãn | 8 | Hào quang xanh, hình đầu chim ưng (lặp) |
| `fx_xuyen_van` | Xuyên Vân Tiễn | 6 | Mũi tên lớn phát sáng kèm vệt mây |
| `fx_hit` | Trúng đòn | 4 | Tia lửa va chạm, ô **96** |
| `fx_levelup` | Lên cấp | 12 | Cột sáng vàng và chữ "升" |
| `fx_boss_slam` | Boss đập đất | 8 | Sóng chấn động vàng đất, ô **384** |

## 6. Điểm khai thác — ô 96×96 px, 2 trạng thái: đầy / đã cạn

`node_quang_sat` (đá xám có vân sắt) · `node_quang_dong` (đá có vân đồng cam) · `node_cay` (cây thông nhỏ, khi cạn còn gốc) · `node_thao_duoc` (bụi cỏ thuốc, có hoa tím)

**Điểm khai thác quý** (hiếm, hồi lâu; có hào quang nhẹ để người chơi dễ nhận ra):
`node_cay_co_thu` (cây cổ thụ già, thân to xoắn, rêu phủ, ánh sáng xanh lục nhạt; ô **128×160**) · `node_mach_ngoc` (vách đá nứt lộ tinh thể ngọc bích xanh lục phát sáng) · `node_huyen_thiet` (khối đá đen ánh tím, như thiên thạch rơi, có vết nứt phát sáng) · `node_linh_chi` (cụm nấm linh chi đỏ nâu bóng trên gốc cây mục, đom đóm vàng bay quanh)

## 7. Icon vật phẩm — 64×64 px, mỗi icon một file `icon_<mã>.png`

| Nhóm | Mã — tên |
|---|---|
| Thuốc | `binh_hp` Bình Máu Nhỏ · `binh_hp2` Bình Máu Lớn · `binh_mp` Bình Nội Lực |
| Vũ khí | `kiem_go` Kiếm Gỗ · `dao_sat` Đại Đao Sắt · `quat_long` Quạt Lông · `cung_go` Cung Gỗ · `dao_tinh_cuong` Đao Tinh Cương · `quat_bat_quai` Quạt Bát Quái · `cung_truc` Cung Trúc · `thanh_long_dao` Thanh Long Đao · `vu_phien` Vũ Phiến · `ban_vuong_cung` Bá Vương Cung |
| Giáp | `ao_vai` Áo Vải · `ao_giap_da` Áo Giáp Da · `giap_sat` Giáp Sắt |
| Mũ | `mu_vai` Mũ Vải · `mu_sat` Mũ Sắt |
| Giày | `giay_vai` Giày Vải · `giay_da` Giày Da |
| Nhẫn | `nhan_dong` Nhẫn Đồng · `nhan_ngoc` Nhẫn Ngọc |
| Nguyên liệu | `quang_sat` Quặng Sắt · `quang_dong` Quặng Đồng · `go` Gỗ · `thao_duoc` Thảo Dược · `da_thu` Da Thú · `nanh_soi` Nanh Sói · `da_cuong_hoa` Đá Cường Hóa |
| Nguyên liệu quý | `go_co_thu` Gỗ Cổ Thụ (khúc gỗ nâu sẫm vân xoắn, ánh xanh) · `ngoc_bich` Ngọc Bích (viên ngọc lục mài giác) · `huyen_thiet` Huyền Thiết (thỏi kim loại đen ánh tím) · `linh_chi` Linh Chi (nấm đỏ nâu bóng) · `da_cuong_hoa_cao` Đá Cường Hóa Cao Cấp (đá tím phát sáng, khắc phù văn vàng) · `huyet_ngoc` Huyết Ngọc (ngọc đỏ máu, có tia sáng bên trong — viền icon màu Sử thi) |
| Thuốc quý | `dan_linh_chi` Linh Chi Đan (viên đan đỏ trong hộp gỗ) |
| Nhiệm vụ | `khan_vang` Khăn Vàng |
| Thú cưỡi | `ngua_nau` · `ngua_o` · `xich_tho` (vẽ đầu ngựa) |
| Kỹ năng | 15 icon kỹ năng theo mục 5, đặt tên `skill_<mã>.png`, kích thước **96×96** |

## 8. Bản đồ — texture nền lặp + đường + vật thể tách riêng (KHÔNG cần tileset Tiled)

Map 1 là game online, rộng **9600×7200 px** (khoảng 7,5 × 10 màn hình điện thoại). Vì vậy **không vẽ một ảnh nền liền**:
ảnh 9600×7200 chiếm gần 270MB bộ nhớ, máy điện thoại không tải nổi. Game tự ghép nền từ 3 lớp:

**Lớp 1 — Texture nền lặp liền mép (seamless), mỗi loại 1 file 512×512 px** (`terrain_<loại>.png`, không cần nền trong suốt)

| File | Dùng cho |
|---|---|
| `terrain_grass.png` | Đồng cỏ quanh thành |
| `terrain_forest.png` | Nền rừng Rừng Đông (cỏ tối hơn, lá rụng, cánh hoa đào) |
| `terrain_hill.png` | Đồi Bắc (cỏ khô lẫn đá sỏi) |
| `terrain_mine.png` | Mỏ Đá Nam (đá, sỏi xám) |
| `terrain_camp.png` | Doanh trại Khăn Vàng (đất khô vàng, vết chân) |
| `terrain_town.png` | Sân lát đá trong thành |
| `terrain_road.png` | Mặt đường đất (game kéo dọc theo đường, bề rộng 96 / 160 / 256 px) |
| `terrain_water.png` | Mặt nước suối (nếu được thì làm 4 frame xếp ngang để nước chuyển động) |

- **Bắt buộc liền mép:** đặt 2×2 ô cạnh nhau không thấy đường nối. Không để chi tiết nổi bật lặp lại dễ thấy (một bông hoa to, một hòn đá lớn).
- Màu lấy theo nhóm "Môi trường" ở STYLE_GUIDE §6. Tương phản thấp, để nhân vật nổi hơn nền.
- Game tự làm mép chuyển tiếp mềm giữa các vùng và viền đường màu `#6B4A22`. Người vẽ không phải vẽ mép.

**Lớp 1b — Mảng trang trí mặt đất (decal), PNG nền trong suốt 256×256** (`decal_<tên>.png`)
Đặt rải rác để nền đỡ lặp: cụm hoa dại, mảng cỏ đậm, vết bùn, đá sỏi, lá rụng, vết bánh xe, tro bếp (trại Khăn Vàng).
Khoảng 3–4 mẫu cho mỗi vùng.

**Bố cục** (vị trí thành, đường, sông và cầu, các khu, trại quái, điểm khai thác) theo **sơ đồ từng map `docs/map_layout_<map_id>.png` (5 map: trac_quan, rung_dong, doi_bac, mo_da_nam, trai_khan_vang) và `docs/map_layout_world.png` (cách 5 map nối nhau)**.
Sơ đồ được xuất thẳng từ dữ liệu server, nên luôn khớp vùng va chạm. Không cần vẽ lại bố cục, chỉ cần vẽ texture, decal và vật thể.

*(Tuỳ chọn, làm sau)* Nếu muốn nền được vẽ tay đẹp hơn: vẽ theo từng mảng **2400×1800** (lưới 4×4), đặt tên `map_trac_quan_ground_<cx>_<cy>.png` với cx, cy chạy từ 0 đến 3. Có mảng nào thì game dùng mảng đó, mảng nào chưa có vẫn dùng texture lặp.

**Lớp 2 — Vật thể tách riêng, mỗi vật 1 file PNG nền trong suốt** (`prop_<tên>.png`, pivot ở giữa chân vật)

Kích thước ô prop: vật nhỏ (giếng, đèn lồng, đá, bụi cây...) **128×128** · cây, nhà **256×256** · công trình lớn (tường thành, cổng thành, lều chỉ huy...) **384×384 đến 512×512**.

- **Thành Trác Quận:** tường thành, cổng thành, nhà mái ngói (3 kiểu), lò rèn có ống khói, quầy tạp hóa, chuồng ngựa, kho, sạp chợ, phủ bang hội, bảng cáo thị, giếng, đèn lồng.
- **Rừng Đông:** cây đào nở hoa (to, nhân vật đi khuất được sau tán), bụi cây, khúc gỗ, đá.
- **Đồi Bắc:** vách đá, hàng rào gỗ nhọn, lều sơn trại.
- **Mỏ Đá Nam:** vách núi, cửa hang, xe goòng.
- **Doanh trại Khăn Vàng:** lều vải vàng, cờ "黄天" (animation phấp phới 4 frame), đống lửa (animation 6 frame), hàng rào, lều chỉ huy lớn.
- **Nước suối:** nếu muốn nước chuyển động, làm thêm 1 lớp phủ nước 4 frame. Không bắt buộc.


## 9. Giao diện (UI)

- Khung cửa sổ kiểu gỗ và giấy cổ, có thể co giãn (9-slice).
- Nút bấm ở 3 trạng thái: thường, đang nhấn, khóa.
- Cần điều khiển ảo (joystick): đế 200px và núm 90px.
- Nút kỹ năng tròn 120px, viền vàng, có lớp phủ hồi chiêu.
- Thanh máu, nội lực, kinh nghiệm.
- Khung avatar 3 hệ.
- Logo game **"Anh Hùng Tam Quốc"** viết thư pháp.

## Thứ tự ưu tiên giao hàng

**Giai đoạn 1 — màn hình game nhìn hoàn chỉnh:**
1. 6 nhân vật người chơi (3 nam trước, sau đó 3 nữ)
2. Bản đồ: texture nền, decal, vật thể trong thành và 4 khu
3. 4 loại quái và boss
4. NPC

**Giai đoạn 2 — làm sau, khi lập trình làm tiếp các hệ thống khác:**
5. VFX · 6. Icon · 7. Thú cưỡi · 8. Điểm khai thác · 9. UI

Trong lúc chờ ảnh, game dùng hình vẽ tạm bằng code. Khi có ảnh, chỉ cần thả file vào `client/assets/sprites/` đúng tên, game tự nhận.
