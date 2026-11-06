# Nhánh P56-weapon: vũ khí P5 Long Văn + P6 Thiên Tướng (12 món)

Ngày 2026-11-06. Làm theo `BRIEF_DOT2.md`, cách làm như nhánh A (`gear/A/notes.md`).
**Credit: 27/40** (3 ảnh pro, key 2, sổ `K2:P56-weapon`). Không có lần làm lại nào.

## Giao
- **Client (bản 1x):** `client/assets/sprites/weapon_{dao,thuong,quat,truong,cung,no}_p{5,6}.png`.
- **Trong nhánh:**
  - `sprites/` chứa bản 1x, @2x và `.json` (grip_px, height_frac, grip_frac, dir_rot).
  - `sprites_entries.json` gồm 12 mục cho luồng chính gộp vào sprites.json. Nhánh này KHÔNG gộp.
- **Cho nhánh icon:** `icon_src/`
  - `weapon_<loai>_p<n>.png`: 64×64, đặt dọc;
  - `*_diag.png`: xoay 45°, mũi hướng lên phải;
  - mỗi bản có thêm @2x 128, đã ép màu §6 và có viền ngoài;
  - `icon_src/full/`: ảnh gốc độ phân giải cao, nền trong.
- **Ảnh duyệt:** `preview_weapons_p56.png`.
  - Bên trái: P4, P5, P6 của từng loại, bản 1x phóng ×3, vạch vàng đánh dấu grip.
  - Bên phải: hero nam mặc sheet giáp P4 (lấy từ client) cầm vũ khí P4/P5/P6, gồm down idle#0, side attack#4, up cast#3. Các lớp sheet, mũ, vũ khí, fg vẽ theo đúng thứ tự trong note của `hand_anchor.json`.
  - Bản phóng ×4 để soi: `work/zoom_1x.png`.

## Cách làm
1. **Ảnh tham chiếu:** `work/ref_<hệ>.png` là ảnh rgba P4 thật của 2 loại cùng hệ, mỗi loại lặp 2 lần (A_P4, A_P4, B_P4, B_P4), đệm khung 4:3.
   - Bỏ bước phác nano, gọi pro thẳng, vì ảnh P4 đã giữ sẵn bố cục và cán. Nhờ vậy để dành được 13 credit cho làm lại, nhưng không cần dùng.
2. **Prompt** nằm ở `prompts/weapon_<hệ>_p5p6.txt`: giữ dáng, chiều dài cán và vị trí cầm của P4, chỉ đổi chất liệu.
   - Quạt, trượng, cung, nỏ ghi rõ "NOT steel".
   - Không vẽ glow, aura.
3. **Cắt:** `tools/weapon_p56.py` gọi `gear/A/tools/weapon_a.py` (`split4` + `export`, không sửa file của A).
   - Thứ tự trái sang phải là A_p5, A_p6, B_p5, B_p6.
   - Ảnh chien ra **nền xám #78878A**, không phải magenta. `remove_background` lấy màu nền theo trung vị viền ảnh nên vẫn tách sạch; đã soi lưỡi đao/thương, không thủng.
4. **Quạt P6:** có tua đỏ treo dưới chuôi, làm ảnh cao hơn.
   - Nếu dùng `export` mặc định (tính cỡ theo cả ảnh) thì thân quạt bị nhỏ đi và grip trượt khỏi cán.
   - `tools/fix_quat_p6.py` tính cỡ và grip theo **thân quạt** (y < 522 trên rgba) như P1–P4, tua vẽ thêm bên dưới.
5. **Ảnh duyệt:** chạy `tools/preview_p56.py`, script này kiểm tra §10 rồi dựng ảnh. `tools/icon_src.py` xuất bản cho nhánh icon.

## Thiết kế
| Loại | P5 Long Văn | P6 Thiên Tướng |
|---|---|---|
| đao | lưỡi thép viền sống vàng, nhô ra từ miệng **đầu rồng vàng**, ngọc bích trên lưỡi, cán sơn đen vòng vàng, quấn dây đỏ | lưỡi thép trắng có vân mây vàng, chắn lửa vàng, cán trắng ngà xen đỏ son, tua đỏ |
| thương | mũi lá đối xứng, sống vàng, đầu rồng ngậm mũi, hạt ngọc bích, tua đỏ, cán đen | mũi lá viền vàng, khâu mây vàng, tua đỏ lớn, cán ngà/đỏ son |
| quạt | lông đen ánh lam, đầu lông trắng, rồng vàng ôm ngọc bích, cán đen, dây lam (màu hệ) | lông trắng ngà, khung mây vàng, ngọc đỏ son, cán ngà, dây lam, tua đỏ |
| trượng | cán đen vòng vàng, **rồng vàng quấn ôm ngọc bích** ở đầu | cán ngà/đỏ son, đầu là vòng vàng mây-mặt trời ôm ngọc trai, có tua đỏ |
| cung | thân sừng sơn đen, vảy rồng vàng, **đầu rồng ở hai đầu cung**, chuôi da xanh lục ốp ngọc | thân ngà sọc đỏ son, đầu cung mây vàng, chuôi da xanh lục, tua đỏ |
| nỏ | cánh đen, **đầu là sừng rồng vàng**, báng đen chạm rồng vàng, ngọc bích, dây xanh lục | cánh và báng ngà, đầu mây vàng, ô sơn đỏ son, lẫy vàng, tua đỏ, dây xanh lục |

## Số đo so với P4 (để `hand_anchor.json` dùng chung, không phải sửa)
- **height_frac / grip_frac:** giống hệt P1–P4 cùng loại (dao 0,95/0,74; thuong 0,98/0,72; quat 0,30/0,88; truong 0,90/0,62; cung 0,55/0,50; no 0,50/0,58). Nỏ giữ `dir_rot` side 90.
- **grip_px:** y trùng P4 ở cả 12 món (lệch 0,00). x lệch so với P4 tối đa 0,46 px (dao_p6), phần lớn dưới 0,3 px. Client đọc grip_px theo từng ảnh.
- **Khung bao 1x (cao × y):** trùng P4 trong khoảng ±1 px:

  | Loại | P4 | P5 | P6 |
  |---|---|---|---|
  | dao | 89 (y11–100) | 90 | 90 |
  | thuong | 92 | 92 | 92 |
  | quat | 29 | 30 | 36 (thân 30 + tua 6 px) |
  | truong | 85 | 84 | 84 |
  | cung | 52 | 52 | 53 |
  | no | 48 | 48 | 48 |

  Trượng và nỏ P5/P6 rộng hơn P4 (đầu rồng, vòng vàng, sừng rồng) nhưng vẫn nằm trong ô 32.
- **§10:** 12 món × (1x, @2x) có 0 màu ngoài §6 và không chạm mép ô. Bản icon_src cũng đã ép màu §6.

## Cần AD xem
- **Quạt ở 1x vẫn nhỏ** (~30 px, theo height_frac 0,30), như P1–P4. P5 đọc là "lông tối, đầu trắng"; P6 là "lông trắng, khung vàng". Khác P4 (lông lam nhạt) nhưng ở 1x không nổi bật bằng các loại khác.
- **Cung/nỏ P5 nền đen:** ở 1x đọc được nhờ vàng và ngọc, nhưng hơi tối trên nền cỏ tối. Nếu cần sáng hơn có thể đổi mặt đen sang #4A5A78 (0 credit).
- **Đầu trượng P6 có ngọc trai trắng ngà:** dùng màu #EFE8D8, không phải màu mới.
