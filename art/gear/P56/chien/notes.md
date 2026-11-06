# Giáp + mũ P5 Long Văn / P6 Thiên Tướng — hệ chien (Mãnh Tướng), nam + nữ — nhánh P56-chien

Ngày 2026-11-06. Theo `art/gear/BRIEF_DOT2.md` (+ BRIEF_DOT1, notes M0). Job copy từ `P34/chien/{nam_p4,nu_p4}` bằng `tools/mkjob.py`.

**Credit theo sổ (key 2, `K2:P56-chien`): 159 / 169** (ngân sách gốc 115; luồng chính cấp thêm dự phòng 18 rồi nâng lên 169).
- Phác nano-banana hướng down: nam P5 + nam P6 = 6.
- Pro, lần đầu: nam P5 ×3, nam P6 ×3, nữ P5 ×3, nữ P6 ×3 = 108.
- Làm lại: side nam P5 + P6 bị vẽ chính diện → v2 vẫn sai, v3 đạt = 36; side nữ P6 v1 người nhỏ, sải chân hẹp (IoU thân 0,898) → v2 đạt = 9.
- Ảnh nguồn đã dùng (`source/raw/`): nam `*_down_v1`, `*_side_v3`, `*_up_v1`; nữ P5 `*_v1`; nữ P6 down/up `v1`, side `v2`.
  Bản trong `<job>/source/raw/*_v1.png` là ảnh đã chọn (chép lại, đổi tên thành v1).
- Cách đạt side: chỉ đưa 1 ref là ảnh rig side, tả thiết kế bằng chữ, thêm dòng "STRICT SIDE PROFILE" (`source/prompts/chien_nam_p*_side_v3.txt`).
  Ref 2 là ảnh chính diện (phác / pro down) thì kéo hình về chính diện. Bản nữ: ref 2 = ảnh pro nam cùng phẩm, cùng hướng (side = nam side v3).

## Giao: 36 file 1x đã chép vào `client/assets/sprites/`

| Bộ | File |
|---|---|
| nam P5 | `hero_chien_nam_p5_{down,side,up}`, `helm_chien_p5_*`, `hero_chien_nam_p5_fg_*` |
| nữ P5 | `hero_chien_nu_p5_*`, `helm_chien_p5_nu_*`, `hero_chien_nu_p5_fg_*` |
| nam P6 | `hero_chien_nam_p6_*`, `helm_chien_p6_*`, `hero_chien_nam_p6_fg_*` |
| nữ P6 | `hero_chien_nu_p6_*`, `helm_chien_p6_nu_*`, `hero_chien_nu_p6_fg_*` |

- Lớp tóc: dùng chung `hair_chien_{nam,nu}_*` (không xuất lại). Sheet giáp đã cấy tóc gốc dưới vùng mũ (`tools/layers34.py`, như P34).
- Mục sprites.json: `sprites_entries.json`, 36 mục (`tools/entries.py`). **Chưa gộp** vào sprites.json.
- Các file @2x nằm trong `<bộ>/sprites/`.

**Ảnh duyệt:**
- `preview_chien_nam_p4p5p6.png`, `preview_chien_nu_p4p5p6.png`: idle#0 và attack#3, 3 hướng. Hàng P4 / P5 / P6, phóng 3x, dưới có bản 1x.
- `<bộ>/preview_p{5,6}_chien_{nam,nu}.png`: 3 hướng × 6 tư thế, cột hero cũ, hàng các lớp.
- `<bộ>/preview_overlay_p{5,6}.png`: viền sheet cũ chồng lên sheet mới.
- `<bộ>/preview/*.gif`.

## Thiết kế
- **P5 Long Văn:** giáp đen tuyền, ánh xanh ở mặt sáng.
  - Rồng vàng nổi ở ngực. Lưng nữ hướng up cũng có rồng.
  - Vai đầu rồng vàng, viền vàng kim, khoá ngọc bích.
  - Viền hệ đỏ: cổ áo, cổ tay, vạt, dây, tua.
  - Mũ đen viền vàng, trán gắn ngọc, 2 sừng rồng vàng ngắn, tua đỏ trên chóp.
- **P6 Thiên Tướng:**
  - Thân trắng ngà, vân mây vàng.
  - Vai và ngực hình đầu sư tử vàng, khoá thắt lưng sư tử.
  - Viền hệ đỏ son: cổ áo, cổ tay, vạt, dây, tua.
  - Mũ ngà-vàng có mào lửa vàng, đôi cánh lông vũ trắng-vàng, tua đỏ.
  - Không áo choàng, không hào quang.
- **Nữ:** đuôi ngựa ra sau mũ (thuộc lớp mũ).

## Tông màu (`tools/tone56.py`, chỉnh trước khi tách lớp)
- **P5:** AD qua luồng chính yêu cầu ĐEN TUYỀN; bỏ ý "#4A5A78 làm tông chính" của brief.
  - Các điểm giáp xanh đen / xám tối được xếp hạng theo độ sáng. Độ sáng được lọc trung vị + gauss trước khi xếp, để thành mảng cel liền, không lốm đốm.
  - 67% tối nhất → #2B2A30; 67–95% → #4A5A78; tiếp theo #6E6A62; 1% sáng nhất → #9AA3AD.
  - Sau khi thu 1x và ép màu §6, đen chiếm khoảng 55–60% diện tích giáp (viền đen sát nét viền bị nuốt vào viền).
  - Vùng mũ (trên đường cổ) lọc mạnh hơn (σ 16), để mũ bóng không lốm đốm phản chiếu.
  - Vàng, ngọc, da giữ nguyên. Viền đỏ: bão hoà ×1,35, sáng ×1,18 (như M0).
- **P6:** điểm trắng / kem ít bão hoà được xếp theo độ sáng lên dải #B7AFA0 → #D8D2C4 → #EFE8D8. Vàng giữ nguyên, viền đỏ son như trên.
  - Ngà bóng (vd 219,193,160) trùng điều kiện màu da. Vì vậy chỉ nhận là da những điểm nằm gần chỗ da của ảnh rig gốc (tư thế khoá).
- Thu mũ: down 100% (riêng nam P6 94%, vì cánh chạm mép phải ở die#3), side 92%, up 85%.

## Sửa so với quy trình P34 (để tránh lỗi đã gặp)
1. **Viền mặt hướng side đứt khúc**: nét viền mũi / cằm / khe giữa mặt và má mũ bị gán vào mũ, rồi dời vào trong mặt khi thu mũ 92%.
   Sửa trong `split.py`: phần MẢNH của mũ sát mặt (≤ 12 px) ở lại lớp mặt; bỏ vụn mũ rời sau khi thu (< 1500 px nguồn); trả nét tối quanh mặt về lớp mặt.
2. **Chân nữ P5 down ngắn hơn** 15 px nguồn, khiến đáy idle bằng 118. `tools/feet.py` dãn đoạn chân y ≥ 960 ×1,089 → đáy bằng 119.
3. **Tai nữ P6 side rời khỏi mặt** (má mũ đã tách ra), tạo mảnh rời 74 px ở ride_walk#3. `tools/dropface.py` bỏ tai khỏi ảnh `_face`: tai sang lớp mũ; khi không đội mũ thì tóc chung có tai gốc.
4. **Thân sau tay hướng side** được tô phẳng (`SIDE_TORSO` trong `specs/gear_common.py`), không inpaint, vì inpaint loang đỏ / da:
   - P5: đen #2B2A30;
   - P6: ngà bóng #B7AFA0 (ngà trung #D8D2C4 thì thành mảng sáng nổi).
5. `prep.py`: mở rộng dải dò căn khung (tỉ lệ 0,85–1,15, dời ±64), vì ảnh nam P6 down lệch 52 px.
6. Bản xem trước cầm đao dùng `weapon_dao_p4` (đao P5/P6 thuộc nhánh weapon).

## Cách chạy
```
tools/mkjob.py <job> <nam_p4|nu_p4> <hero> <tier>
tools/run_job.sh <job> <hero> <tier> prep split
[tools/feet.py | tools/dropface.py]
tools/clean_src.py <job> <hero> <tier>
tools/chain.sh "<job> <hero> <tier>"...
```
- `chain.sh` chạy tuần tự: rig (render Godot) [+ anchor cho nữ] → `layers34.py` → `fg_layer.py` → `preview.py`.
- Sau đó chạy `tools/p4p5p6.py <nam|nu>` và `tools/entries.py`.
- Mọi lượt render đều dùng Godot (Docker), không lượt nào treo (mỗi bộ khoảng 4–5 phút).

## Kiểm tra (đo bằng máy; chi tiết trong `work/layers_<bộ>.txt`, `work/preview_<bộ>.txt`, `work/rig_<bộ>.log`)
- 0 màu ngoài bảng §6 ở mọi file giao (1x và @2x). Không file giao nào chạm mép ô.
- Render Godot các bản giao (giáp / full / hair / dao): OK cả 4 bộ.
  - Chỉ có `maska/maskb` side die#5 chạm mép dưới, do đao (không giao; giống P34).
- Mảnh rời (alpha > 40): ghép giáp+mũ và giáp+tóc chung = 0 ở mọi bộ, mọi hướng, 1x và @2x.
- Đáy idle y = 119 ở mọi bộ, mọi hướng.
- Cao khi đội mũ (down / side / up):

  | Bộ | down | side | up |
  |---|---|---|---|
  | nam P5 | 97 | 96 | 92 |
  | nam P6 | 98 | 95 | 92 |
  | nữ P6 | 96 | 96 | 93 |
  | nữ P5 | 96 | 95 | 94 |

- IoU Godot/Python thấp nhất: nam P5 0,9988; nam P6 0,9991; nữ P6 0,9984; nữ P5 0,9988.
- Cũ/mới (thân y ≥ 70, có đao): lệch tâm TB ≤ 0,52 px. Tối đa ≤ 1,5 px, trừ hàng die (2,2–2,4 px, vì mũ / cánh rơi vào vùng đo).

## Cần AD xem
- **Độ đen P5:** đã theo tỉ lệ AD. Mũ hướng up còn vài mảng phản chiếu xanh (#4A5A78) trên nền đen.
- **Thân sau tay hướng side** (attack / cast / die) là mảng phẳng không hoa văn: P5 đen (ít lộ), P6 ngà bóng (thấy rõ hơn).
  Xem `nam_p6/preview_p6_chien_nam.png`, cột attack#4 / cast#3.
- **Sheet giáp không dùng một mình** (như P34): vùng đầu có điểm tóc cấy, và nữ P6 side không có tai. Game luôn chồng mũ hoặc tóc lên.
- **Nữ P5 side:** sheet 1x được thêm tay 1 điểm viền (175,712; hàng die#1) để nối điểm lẻ của `hair_chien_nu_side` (layers34 không tự nối được). Sau khi thêm: 0 mảnh rời.
- **Mặt P6** (nam + nữ, hướng down) tối hơn P5 một chút (#DCB17F nhiều hơn #FFBD77), do ảnh Meshy tô bóng mặt khác. Chưa chỉnh.
- **Mũ P6 cao / rộng:** không chạm mép ở mọi frame, nhưng sát mép hơn P4 (nam P6 down đã thu 94%).
- **Nam side và nữ P6 side** dùng ảnh vẽ lại.
  - Nam side v3 vẽ không có ref thiết kế, nên chi tiết khác nhẹ bản down: P5 có rồng ở vai thay vì ở ngực; P6 có mào lửa.
