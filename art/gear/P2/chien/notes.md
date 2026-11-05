# P2-chien — Giáp P2 Bì Giáp, Mãnh Tướng nam + nữ (2026-11-06)

**Credit (sổ, key 2, "K2:P2-chien"): 75/79** (luồng chính nâng ngân sách 70 → 79 để vẽ lại nam side).
- 12 credit hỏng vì lỗi prompt của mình: mô tả trang phục bị ghi thành chữ "C", nên AI vẽ lại y ảnh gốc. Gồm 1 phác nano (3) và 1 pro down (9). Ảnh để ở `nam/source/raw/_wasted/`; sổ có ghi chú "BỎ".
- 9 credit nữa hỏng: ảnh pro nam side đầu tiên ra góc 3/4 chính diện. Ảnh để ở `nam/source/raw/_wasted/chien_nam_p2_side_v1_sai_goc.png`.
- 7 ảnh pro dùng được (63): nam down/up, nam side v2, nữ down/side/up. Không phác: bản pro down nam làm tham chiếu thiết kế cho nam side/up và nữ; nam side v2 dùng thêm ảnh nữ side P2 làm tham chiếu.

## Trạng thái — XONG cả 2 hero × 3 hướng, đã chép client
| Hero | Client (1x) |
|---|---|
| chien_nu | `hero_chien_nu_p2_{down,side,up}`, `helm_chien_p2_nu_*`, `hero_chien_nu_p2_fg_*` |
| chien_nam | `hero_chien_nam_p2_{down,side,up}`, `helm_chien_p2_*`, `hero_chien_nam_p2_fg_*` |

Mục `sprites.json` cho luồng chính gộp: `nu/sprites_entries.json`, `nam/sprites_entries.json`.

**Chien nam side (vẽ lại bằng prompt v2):**
- Căn khung theo thân làm chân sải lệch ảnh gốc (IoU thân 0,846) và đáy chân cao 7 px. Bước căn khung (`nam/tools/prep.py`) đã thêm việc dời dọc cho đáy trùng gốc.
- Mặt lệch mặt gốc (25, −4) px, làm lớp tóc chung `hair_chien_nam` ghép ra 2 mặt.
  - Cách sửa (`nam/tools/split.py`, `HEAD_SHIFT`): dời riêng phần đầu, tức nội dung trong đa giác `head` tới đường cổ + 15 px.
  - Sau đó bỏ các mảnh viền mỏng sót quanh cổ.
  - Lệch màu khi ghép tóc chung (> 40) giảm từ 5.044 xuống 2.464 px ở 1x. Phóng to mặt liền, không còn 2 mặt.

## Cách làm (bản copy của B/chien cho nam, D/chien_nu cho nữ; thư mục `nam/`, `nu/`)
- **Prompt:** `*/source/prompts/`.
  - Giáp lá da thuộc nâu đỏ (#8C5A3C / #6B3A22 / #5A3A22), đinh đồng #C9873A.
  - Dây buộc, cổ áo, viền vạt ĐỎ (nhận diện chien).
  - Mũ da cứng, vành đồng, đinh đồng, tai mũ, tua đỏ. Nữ: đuôi ngựa ra sau mũ.
- **Căn khung:** IoU thân: nam down 0,989, up 0,997; nữ 0,995 / 0,998 / 0,975.
- **Chỉnh tông** (`*/tools/tone.py`): không dải thép.
  - Viền đỏ chỉ nhận điểm đỏ bão hoà cao (hue 350°–8°, sat > 0,55, ×1,2). Bản P1 bắt nhầm cả da thuộc nâu đỏ thành đỏ rực.
- **Tách mũ** (`*/tools/split.py`):
  - Thu mũ side 92%, up 85% (theo BRIEF), neo ở đường cổ (HELM_CUT), không neo đáy hình bao.
  - Đường cổ: nam 548 / 548 / 562; nữ 548 / 548 / 552.
  - Đáy tai mũ thò quá đường cổ: nhận cả màu da nâu (mũ da), không chỉ xám/tối như mũ sắt.
  - **Nữ:** lớp mũ = mũ + toàn bộ tóc lộ (đuôi ngựa), như P1 nữ.
    - Hướng up: đuôi ngựa dưới đường cổ giữ nguyên chỗ khi thu mũ; thu cả thì hở lỗ trên lưng giáp.
    - Chóp tua mũ cao hơn đỉnh đa giác `head` của rig nữ hướng up, gây mảnh rời ở `ride_walk`: đã cắt bỏ phần ngoài đa giác đầu.
- **Spec:**
  - `crop_full: True`, `fig_h`/`feet_y` theo ảnh rig gốc.
  - Spec nam bỏ qua hướng chưa có ảnh nguồn.
  - Sửa lại `tier == "p1"` (sed đổi nhầm thành p2) để vẽ bù thân side chỉ áp cho P1.
- **Render:** `render_all.sh`, tuần tự, Godot có alarm 300 s rồi chuyển sang frames_py. Không lượt nào treo.
- **Lớp tóc:** dùng chung `hair_chien_nam_*` / `hair_chien_nu_*` đã có trong client, không xuất lại. File `nu/sprites/hair_*` chỉ để kiểm tra.

## Kiểm tra
- 0 màu ngoài §6 (1x và @2x) mọi file. Sheet giáp, mũ, fg không chạm mép, không mảnh rời.
  - Các bản mask / dao chạm mép (side/die#5, nam up/cast#4) không giao.
- Đáy idle y = 119 mọi hướng.
- IoU Godot/Python ≥ 0,9985, trừ sheet giáp nam side (walk#4/5: 0,9957 = 9 px lệch ở đầu chỉ còn mặt nhỏ). Bản có mũ / tóc ≥ 0,9992.
- Cao khi có mũ: nữ 97 / 94 / 95 px; nam 99 / 95 / 91 px.
- **Ghép giáp + mũ so với bản full:** nữ lệch 123 / 402 / 147 px (1x), @2x 1 / 88 / 0; nam 307 / 410 / 131 px. Lệch chỉ ở mép khử răng cưa.
- **Cũ/mới (thân):**
  - nữ: lệch tâm TB 0,07 / 0,26 / 0,32 px, max 3,1 px (up die#5); IoU TB 0,992 / 0,977 / 0,979.
  - nam: TB 0,16 / 1,09 / 0,26 px, max 3,85 px (up die#5); IoU TB 0,987 / 0,899 / 0,988. Side thấp hơn vì chân sải khác ảnh gốc; thân và đầu vẫn bám khớp xương.
- **Nam giáp + tóc chung (`hair_chien_nam`):** lệch màu vài nghìn px, giống B/chien: tóc chung lấy theo mặt P3, mặt P2 lộ qua lỗ. Phóng to không thấy viền hay lỗ.

## Cần AD xem
- Lá da có nhiều điểm dây buộc đỏ, nên ở 1x giáp hơi lấm tấm đỏ, nhưng vẫn đọc ra giáp da.
- Hướng up, mũ da nam che gần hết tóc; dưới vành có một dải tóc đen (thuộc lớp mũ).
- Chien nam P2 hướng side: chân sải hơi khác ảnh gốc, thân lệch tâm TB 1,1 px.

Ảnh duyệt:
- nữ: `nu/preview_chien_nu_p2.png`, `nu/preview_overlay_chien_nu_p2.png`, `nu/preview/` (30 GIF);
- nam: `nam/preview_chien_nam_p2.png`, `nam/preview_overlay_chien_nam_p2.png`, `nam/preview/` (30 GIF).
