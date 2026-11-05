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
| Đồi Bắc / Trại KV | `fence_v` (hàng rào chạy Bắc–Nam, nhìn từ trên) | `prop_fence_v.png` | 128×256 | 34×256 (dải lặp dọc) | **chưa** (server có fence dọc nhưng chung kind `fence`) |
| Đồi Bắc / Mỏ Đá Nam | `pine` (cây thông) | `prop_pine.png` | 256 | 166×220 | **chưa** (server chỉ có `tree` cho mọi khu) |
| Đồi Bắc | `bandit_tent` (lều sơn trại) | `prop_bandit_tent.png` | 256 | 216×176 | **chưa** (trại `son_tac` đang đặt `tent`) |
| Mỏ Đá Nam | `mine_wall` (vách núi, màu `#8C8579`) | `prop_mine_wall.png` | 384 | 368×133 | **chưa** (mỏ đang dùng tường `cliff`) |
| Mỏ Đá Nam | `cave` (cửa hang + ray) | `prop_cave.png` | 384 | 348×300 | **chưa** |
| Mỏ Đá Nam | `minecart` (xe goòng) | `prop_minecart.png` | 128 | 100×88 | **chưa** |
| Trại Khăn Vàng | `tent` (lều vải vàng) | `prop_tent.png` | 256 | 222×196 | có (deco `tent`) |
| Trại Khăn Vàng | `flag` (cờ 黃天) | `prop_flag.png` + `prop_flag_anim.png` | 256 (dải 4 frame: 1024×256) | 102×232 | có (deco `flag`) |
| Trại Khăn Vàng | `fire` (đống lửa) | `prop_fire.png` + `prop_fire_anim.png` | 128 (dải 6 frame: 768×128) | 100×95 | có (deco `fire`) |
| Trại Khăn Vàng | `command_tent` (lều chỉ huy) | `prop_command_tent.png` (cờ 黃天 2 bên, biển 帥 trên cửa) | 512 | 488×251 | **chưa** (trại boss đang đặt 3 × `tent`) |
| Trại KV ("Rừng Cháy") | `tree_burnt` (cây cháy, thân than + vết lửa âm ỉ) | `prop_tree_burnt.png` | 256 | 191×200 | **chưa** (server đặt `tree` ở Rừng Cháy) |
| Thành Trác Quận | `gate_side` (cổng Đông/Tây) | `prop_gate_side.png` | 256×384 | 202×277 | có (deco `gate_side`), nhưng client đang map `gate_side` → `prop_gate` |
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
3. Kind server chưa đặt: `pine` (cây thông — nên dùng thay `tree` khi zone ground = `hill` / `mine`), `bush`, `log` (Rừng Đông), `bandit_tent` (thay `tent` ở trại `son_tac`), `mine_wall` (thay `cliff` khi zone ground = `mine`),
   `cave`, `minecart` (Mỏ Đá Nam), `command_tent` (trại `trinh_vien_chi`), `fence_v` (rào chạy dọc).
4. `tree` hiện là cây đào cho **mọi** khu. Đã có `prop_pine` cho Đồi Bắc + Mỏ Đá Nam (server/client cần chọn theo zone). Cây cháy `prop_tree_burnt` cho "Rừng Cháy" (Trại KV) — kind mới `tree_burnt`, server/client cần chọn theo zone.
5. `portal_view.gd` giãn cả ảnh `prop_portal` về rộng `span+40` (= 360 px mép N/S, 220 px mép Đ/T). Khoảng giữa 2 cột ≈ 150 px thế giới, hẹp hơn vùng kích hoạt 320 px —
   chấp nhận được vì vùng sáng dưới đất vẫn do client vẽ.

## Cổng Đông/Tây `prop_gate_side` — cho lập trình đặt
- Ô 256×384, pivot theo quy ước chung: **giữa cạnh dưới, cách đáy 8 px** (hàng có hình thấp nhất y=375).
- Đặt pivot tại **(tâm tường dọc, mép Nam của khoảng hở tường)** = đúng gốc deco server `gate_side` (`tx + t/2`, `cy + side + 1`). Tỉ lệ 1,0.
- Khoảng hở tường 256 px (đường W_MAIN). Mặt cổng (vòm) rộng 182 px, chân trùng mép Nam khoảng hở → tường dọc phía Nam
  (`prop_wall_town_v`, dải x=8..120 của ô 128, tâm dải = tâm cổng) bắt đầu ngay dưới chân cổng. Lầu cổng cao tới ~20 px trên mép Bắc khoảng hở,
  che đầu khúc tường phía Bắc (client đã tắt mặt tiền đầu tường khi nằm sau cổng). Xem `preview_gate_side.png`.
- Cần sửa 1 dòng client: `DECO_PROP["gate_side"] = ["prop_gate_side", 1.0]` (đang là `prop_gate`).
- Cách làm (không AI, 0 credit, `build.py gate_side`): ghép từ ảnh đã duyệt `map/sprites/prop_gate@2x.png` — lầu cổng thu 0,6 + khúc mặt tường quanh vòm
  (giữ tỉ lệ 1:1, cắt hẹp, viền lại 2 mép cắt), cửa gỗ tô thành lòng vòm tối = cổng mở. Cùng vật liệu/màu với cổng mặt tiền và tháp góc.
- Quy ước hình học (cố ý, kiểu RPG 2D): đường đi Đông–Tây xuyên qua khoảng hở, nhưng lối đi tối vẽ ở mặt Nam để đọc ra ngay là "cổng";
  nhân vật đi qua sẽ khuất sau cổng → client làm mờ như cổng N/S.

## Cách làm
- 11 ảnh `nano-banana` image-to-image, tham chiếu style `buoc1/source/raw/prop_cay_dao_v1.png`, nền magenta, đoạn CAMERA "nhìn thẳng mặt trước, 1 mặt,
  đáy nằm ngang". Không ảnh nào ra isometric. Prompt: `source/prompts/*_v1.txt`, ảnh gốc + json: `source/raw/`.
- Hậu kỳ: `work/build.py` (gọi hàm của `art/tools/process_sprite.py`, không sửa tool chung): lọc trung vị khử nhiễu hạt, xoá nền, viền ngoài 2 px,
  ép bảng màu §6; tách 3 vật (bụi/khúc gỗ/đá) từ 1 ảnh; xoay khúc gỗ −14° cho nằm ngang; ép 3 tông cel cho vải lều chỉ huy (`#E0B23A`),
  vách đồi (`#A89A7E`, AI vẽ nâu), vách mỏ (`#8C8579`), vải cờ; đổi quầng hồng quanh xoáy cổng sang `#2A8FA8`;
  viết chữ **phồn thể 黃天** (STHeiti Medium có glyph phồn thể, màu viền `#2A1A12`) lên cờ và 2 lá cờ lều chỉ huy; biển gỗ trên cửa lều chỉ huy ghi **帥**
  (trại của Trình Viễn Chí — không dùng 天公將軍 vì đó là Trương Giác, boss khu 2).
- Vẽ bằng thuật toán (không AI): `prop_fence` (cọc gỗ `#8A5A34`, bóng xoay hue, highlight, viền 2 px, dây `#B9A27E`).
- `prop_fence_v` (vẽ lại theo chỉ đạo art director): nhìn từ trên (top-down 3/4) — cột mũi cọc nhọn (mặt sáng trên-trái, tối dưới-phải, thấy 1 đoạn thân mặt Nam)
  nằm giữa 2 thanh ngang chạy dọc, dây buộc mỗi 64 px. Cùng màu `prop_fence`. Cách `make_wall_v.py`: vẽ 3 ô chồng dọc ở 4x, lấy ô giữa → **lặp dọc liền mép
  bước 256 px** (16 cọc / ô). Dải rộng 34 px ở giữa ô 128 (khối va chạm 30). Ngoại lệ có chủ đích: chạm mép trên/dưới, không có pivot 8 px (là dải lặp như `prop_wall_town_v`).
- `prop_pine`: 1 lượt nano-banana (tham chiếu cây đào), ô 256, cao 220 px.
- `prop_tree_burnt` (Đợt 3): 1 lượt nano-banana (tham chiếu cây đào), ô 256, cao 200 px (gần bằng cây đào 195). Khói AI vẽ bán trong suốt trên nền magenta →
  bỏ khói trước khi xoá nền (khói trên nền → nền, khói đè thân → màu thân `#5A4632`); còn vài vệt tro xám trên cành.
- `prop_tree` = copy `buoc1/sprites/prop_cay_dao.png` (anchor đã duyệt).
- Kiểm tra: `work/check.py`; preview: `work/preview.py`.

| Ảnh gốc | Task id |
|---|---|
| prop_small_forest_v1 (bụi, khúc gỗ, đá) | 01a1aabf-638a-751e-8c63-49a45b0a4c43 |
| prop_cliff_v1 | 01a1aabf-638e-73c9-b001-36480e0b3f43 |
| prop_mine_wall_v1 | 01a1aabf-6378-7521-bc72-bb238f4ed423 |
| prop_tree_burnt_v1 (Đợt 3) | xem `source/raw/prop_tree_burnt_v1.json` |
| prop_pine_v1 (bổ sung) | xem `source/raw/prop_pine_v1.json` |
| còn lại (cave, minecart, bandit_tent, tent, command_tent, flag, fire, portal) | xem `source/raw/<tên>.json` |

## Kiểm tra (§10) — 21 file 1x
| Mục | Kết quả |
|---|---|
| Điểm ảnh ngoài bảng §6 (`palette_from_style_guide()`) | **0** ở mọi file |
| Hàng có hình thấp nhất | = cao ô − 9 ở mọi file và mọi frame (119 / 247 / 375 / 503), trừ `prop_fence_v` (dải lặp dọc, cố ý) |
| Chạm mép ô | không file nào, trừ `prop_fence_v` (mép trên/dưới, để lặp liền) |
| Viền hồng magenta (R,B > 180, G < 110) | 0 điểm |
| Góc nhìn | chính diện, đáy ngang (soát mắt từng ảnh) |
| Xem 50% | `preview_*_50pct.png` — vẫn đọc rõ lều, cờ, lửa, cổng |

## Preview (trên texture khu tương ứng, có hero ô 128 để so tỉ lệ)
`preview_rung_dong.png` (forest) · `preview_doi_bac.png` (hill) · `preview_mo_da_nam.png` (mine) · `preview_trai_khan_vang.png` (camp) · `preview_portal.png` (grass), `preview_gate_side.png` (cổng Đông/Tây giữa 2 đoạn tường dọc + đường Đông–Tây + hero), mỗi cái có bản `_50pct`.
`preview_trai_khan_vang.png` có thêm cây cháy.

## Credit
11 lượt nano-banana có ảnh tham chiếu, không dùng pro, không làm lại lượt nào. Số dư Meshy 438 → 348 trong lúc chạy (giảm 90), nhưng tài khoản dùng chung
và các nhánh khác chạy song song (sau đó số dư còn giảm tiếp 12 dù nhánh này không gọi thêm), nên 90 là **mức trần**; `credits_spent` trong từng json
tính theo chênh lệch số dư nên bị đếm trùng, không cộng được. Số dư khi xong: 336.
Bổ sung (art director): **1 lượt nano-banana = 3 credit** (`prop_pine_v1`); cờ, biển 帥, `fence_v` làm bằng thuật toán, không tốn credit.
Đợt 3: **1 lượt nano-banana = 3 credit** (`prop_tree_burnt_v1`); `prop_gate_side` ghép bằng script, 0 credit.

## Còn mở
- Đã chốt (art director): thông cho Đồi Bắc + Mỏ (`prop_pine`), chữ phồn thể 黃天, biển 帥, `fence_v` nhìn từ trên.
- Đợt 3 (2026-11-05): đã làm `prop_tree_burnt` và `prop_gate_side`.


## Cổng nghiêng vẽ lại đúng phối cảnh (2026-11-05)
Bản cũ (quay vòm về phía Nam, đọc như cái cửa nằm trên mặt thành) lưu ở `work/prop_gate_side_v1_quaynam.png`.
Bản mới vẽ bằng thuật toán `art/tools/make_gate_side.py`, 0 credit:
- đế đất nện rộng hơn dải tường, thấy mặt trên + mặt Nam ĐẶC (không vòm), răng cưa mép Nam;
- 2 miệng vòm tối ở mép Tây và mép Đông: đường Đông–Tây chui qua lòng cổng;
- lầu cổng mái ngói nóc chạy DỌC (Bắc–Nam), thấy 2 mái nghiêng + đầu hồi Nam, cột đỏ và cửa song dưới hiên Nam.
Ô, pivot, cách đặt giữ nguyên như bản cũ (256×384, chân giữa đáy cách đáy 8 px = mép Nam khoảng hở, tâm x = tâm dải tường dọc).
Vẽ là cổng TÂY (lan can răng cưa bên trái như `prop_wall_town_v`); cổng ĐÔNG lật ngang, giống tường dọc.
