# Prop 4 khu ngoài + cổng dịch chuyển (nhánh C)

Ngày: 2026-11-05 · Theo YEU_CAU_SPRITE §8, STYLE_GUIDE §4/§6/§10, PROMPT_MESHY G1–G3.
Mọi bản 1x đã copy vào `client/assets/sprites/` (không copy @2x, không copy preview).

## Kind → file → ô

Pivot: giữa cạnh dưới, hàng có hình thấp nhất = cao ô − 9 (cách đáy 8 px). Nhìn chính diện, không isometric.

| Khu | Kind (tên trong game) | File | Ô (px) | Vật 1x (px) | Server đã đặt? |
|---|---|---|---|---|---|
| Rừng Đông | `tree` (cây đào nở hoa) | `prop_tree.png` | 256 | 240×195 | có (deco `tree`, mọi khu) |
| Rừng Đông | `bush` | `prop_bush.png` | 128 | 85×66 | **chưa** |
| Rừng Đông | `log` (khúc gỗ) | `prop_log.png` | 128 | 88×50 | **chưa** |
| Rừng Đông / mọi khu | `rock` | `prop_rock.png` | 128 | 96×69 | có (deco `rock` + tường `rock`) |
| Đồi Bắc | `cliff` (vách đá đồi, màu `#A89A7E`) | `prop_cliff.png` | 384 | 368×100 | có (tường `cliff`) |
| Đồi Bắc / Trại KV | `fence` (hàng rào gỗ nhọn, chạy ngang) | `prop_fence.png` | 256 | 245×84 | có (tường `fence`) |
| Đồi Bắc / Trại KV | `fence_v` (hàng rào chạy Bắc–Nam) | `prop_fence_v.png` | 128×256 | 25×233 | **chưa** (server có fence dọc nhưng chung kind `fence`) |
| Đồi Bắc | `bandit_tent` (lều sơn trại) | `prop_bandit_tent.png` | 256 | 216×176 | **chưa** (trại `son_tac` đang đặt `tent`) |
| Mỏ Đá Nam | `mine_wall` (vách núi, màu `#8C8579`) | `prop_mine_wall.png` | 384 | 368×133 | **chưa** (mỏ đang dùng tường `cliff`) |
| Mỏ Đá Nam | `cave` (cửa hang + ray) | `prop_cave.png` | 384 | 348×300 | **chưa** |
| Mỏ Đá Nam | `minecart` (xe goòng) | `prop_minecart.png` | 128 | 100×88 | **chưa** |
| Trại Khăn Vàng | `tent` (lều vải vàng) | `prop_tent.png` | 256 | 222×196 | có (deco `tent`) |
| Trại Khăn Vàng | `flag` (cờ 黄天) | `prop_flag.png` + `prop_flag_anim.png` | 256 (dải 4 frame: 1024×256) | 102×232 | có (deco `flag`) |
| Trại Khăn Vàng | `fire` (đống lửa) | `prop_fire.png` + `prop_fire_anim.png` | 128 (dải 6 frame: 768×128) | 100×95 | có (deco `fire`) |
| Trại Khăn Vàng | `command_tent` (lều chỉ huy, cờ 黄天 2 bên) | `prop_command_tent.png` | 512 | 488×251 | **chưa** (trại boss đang đặt 3 × `tent`) |
| Cổng | `prop_portal` | `prop_portal.png` | 384 | 360×326 | có (`map.portals[]`, `portal_view.gd`) |

## Animation
- Dải ngang, ô đều nhau, frame 0 ở trái: `prop_flag_anim.png` 4 frame (ô 256), `prop_fire_anim.png` 6 frame (ô 128). Gợi ý 8 fps.
- `prop_flag.png` / `prop_fire.png` = frame 0 (vì `deco_view.gd` hiện vẽ **cả ảnh** dưới tên kind). Mọi frame cùng khung cắt, cùng tỉ lệ, pivot không đổi.
- Cách làm: AI chỉ vẽ 1 frame; cờ = dời từng hàng vải theo sin (biên độ tăng dần xuống dưới, cột cờ đứng yên); lửa = tách lớp ngọn lửa,
  co giãn cao/thấp quanh chân lửa + lắc ngang theo sin, củi/đá phía trước vẽ đè lại, 3 tia lửa (`#FFF1B0/#FFD34D/#FF7A2A`) bay lên lệch pha.

## Cho lập trình (không sửa code client/server — chỉ ghi lại)
1. **Tường `cliff` / `fence` / `rock` đang bị kéo giãn cả ảnh** (`deco_view.gd` `_draw`: `draw_texture_rect(tex, rect w × h+48)`). Ô vuông có nhiều
   khoảng trống phía trên nên vách/rào sẽ bị bẹp nhỏ. Nên vẽ theo `SpriteSheets.prop_metrics()` (vùng `used`) và lặp ngang ảnh theo bề rộng
   như `_draw_wall_h` của tường thành (rào: lặp theo bước = bề rộng `used`; vách: lặp hoặc giãn ngang nhẹ). Rào dọc (rect hẹp, cao) nên dùng `prop_fence_v` lặp dọc.
2. Có `prop_fire.png` / `prop_flag.png` thì client tắt `_process` → lửa/cờ đứng yên. Cần đọc `prop_<kind>_anim.png` (số frame = rộng / cao) để chạy animation.
3. Kind server chưa đặt: `bush`, `log` (Rừng Đông), `bandit_tent` (thay `tent` ở trại `son_tac`), `mine_wall` (thay `cliff` khi zone ground = `mine`),
   `cave`, `minecart` (Mỏ Đá Nam), `command_tent` (trại `trinh_vien_chi`), `fence_v` (rào chạy dọc).
4. `tree` hiện là cây đào cho **mọi** khu (cả Đồi Bắc, Mỏ, Trại, đồng cỏ). Nếu muốn cây khác theo khu (thông, cây cháy ở "Rừng Cháy") cần thêm kind + ảnh.
5. `portal_view.gd` giãn cả ảnh `prop_portal` về rộng `span+40` (= 360 px mép N/S, 220 px mép Đ/T). Khoảng giữa 2 cột ≈ 150 px thế giới, hẹp hơn vùng kích hoạt 320 px —
   chấp nhận được vì vùng sáng dưới đất vẫn do client vẽ.

## Cách làm
- 11 ảnh `nano-banana` image-to-image, tham chiếu style `buoc1/source/raw/prop_cay_dao_v1.png`, nền magenta, đoạn CAMERA "nhìn thẳng mặt trước, 1 mặt,
  đáy nằm ngang". Không ảnh nào ra isometric. Prompt: `source/prompts/*_v1.txt`, ảnh gốc + json: `source/raw/`.
- Hậu kỳ: `work/build.py` (gọi hàm của `art/tools/process_sprite.py`, không sửa tool chung): lọc trung vị khử nhiễu hạt, xoá nền, viền ngoài 2 px,
  ép bảng màu §6; tách 3 vật (bụi/khúc gỗ/đá) từ 1 ảnh; xoay khúc gỗ −14° cho nằm ngang; ép 3 tông cel cho vải lều chỉ huy (`#E0B23A`),
  vách đồi (`#A89A7E`, AI vẽ nâu), vách mỏ (`#8C8579`), vải cờ; đổi quầng hồng quanh xoáy cổng sang `#2A8FA8`;
  viết chữ 黄天 (STHeiti, màu viền `#2A1A12`) lên cờ và 2 lá cờ lều chỉ huy.
- Vẽ bằng thuật toán (không AI): `prop_fence`, `prop_fence_v` (cọc gỗ `#8A5A34`, bóng xoay hue, highlight, viền 2 px, dây `#B9A27E`).
- `prop_tree` = copy `buoc1/sprites/prop_cay_dao.png` (anchor đã duyệt).
- Kiểm tra: `work/check.py`; preview: `work/preview.py`.

| Ảnh gốc | Task id |
|---|---|
| prop_small_forest_v1 (bụi, khúc gỗ, đá) | 01a1aabf-638a-751e-8c63-49a45b0a4c43 |
| prop_cliff_v1 | 01a1aabf-638e-73c9-b001-36480e0b3f43 |
| prop_mine_wall_v1 | 01a1aabf-6378-7521-bc72-bb238f4ed423 |
| còn lại (cave, minecart, bandit_tent, tent, command_tent, flag, fire, portal) | xem `source/raw/<tên>.json` |

## Kiểm tra (§10) — 18 file 1x
| Mục | Kết quả |
|---|---|
| Điểm ảnh ngoài bảng §6 (`palette_from_style_guide()`) | **0** ở mọi file |
| Hàng có hình thấp nhất | = cao ô − 9 ở mọi file và mọi frame (119 / 247 / 375 / 503) |
| Chạm mép ô | không file nào |
| Viền hồng magenta (R,B > 180, G < 110) | 0 điểm |
| Góc nhìn | chính diện, đáy ngang (soát mắt từng ảnh) |
| Xem 50% | `preview_*_50pct.png` — vẫn đọc rõ lều, cờ, lửa, cổng |

## Preview (trên texture khu tương ứng, có hero ô 128 để so tỉ lệ)
`preview_rung_dong.png` (forest) · `preview_doi_bac.png` (hill) · `preview_mo_da_nam.png` (mine) · `preview_trai_khan_vang.png` (camp) · `preview_portal.png` (grass), mỗi cái có bản `_50pct`.

## Credit
11 lượt nano-banana có ảnh tham chiếu, không dùng pro, không làm lại lượt nào. Số dư Meshy 438 → 348 trong lúc chạy (giảm 90), nhưng tài khoản dùng chung
và các nhánh khác chạy song song (sau đó số dư còn giảm tiếp 12 dù nhánh này không gọi thêm), nên 90 là **mức trần**; `credits_spent` trong từng json
tính theo chênh lệch số dư nên bị đếm trùng, không cộng được. Số dư khi xong: 336.

## Còn mở
- Có cần cây theo khu (thông Đồi Bắc, cây cháy Trại KV) không — hiện mọi khu dùng cây đào.
- Chữ trên cờ là 黄天 (giản thể, giống tài liệu); nếu muốn phồn thể 黃天 thì sửa 1 dòng trong `build.py`.
- Lều chỉ huy: biển gỗ trên cửa để trống (có thể viết tên, ví dụ 天公將軍).
