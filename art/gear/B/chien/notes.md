# B-chien — Giáp P1 Bố Y, Mãnh Tướng nam (3 hướng)

Ngày: 2026-11-05.

**Credit theo sổ `art/gear/credit_ledger.md`: 30/30**
- 1 bản phác nano-banana (3).
- 3 bản pro (27).
- Có 1 dòng 0 credit: lỗi đường dẫn trước khi gọi API, đã sửa về 0.

## Giao (`client/assets/sprites`, bản 1x)

| File | Nội dung |
|---|---|
| `hero_chien_nam_p1_{down,side,up}.png` | Sheet giáp P1: áo vải thô nâu, viền / dây buộc / dây lưng thắt nút ĐỎ, quấn xà cạp. Lưới, pivot và animation như sheet hero. Đầu chỉ còn mặt (hướng up: không có đầu). |
| `helm_chien_p1_{dir}.png` | Lớp "mũ" P1 = **khăn vấn đỏ + phần tóc lộ của ảnh P1** (búi, mai tóc, sau gáy, tai hướng up). Khăn vấn không trùm hết tóc nên tóc lộ thuộc lớp này. |
| `hero_chien_nam_p1_fg_{dir}.png` | Lớp đè vũ khí (tay, vai...), như M0. Dùng chung `hand_anchor.json` (chien), vì rig không đổi. |

- **Lớp tóc khi không đội mũ:** dùng chung `hair_chien_nam_<dir>` (M0), không xuất lại.
- **Thứ tự vẽ:** giống M0, xem `art/gear/notes.md`.
- **`sprites_entries.json`:** mục cho luồng chính gộp vào `sprites.json`.

Ảnh duyệt:
- `preview_p1_chien_nam.png`: bản có khăn + đao P1, đao lấy từ ảnh phác M1 (`gear/work/rgba/weapon_dao_p1.png`).
- `preview_overlay_p1.png`
- `preview/*.gif`: 30 GIF.

## Cách làm (khác M0)
1. **Prompt:** `source/prompts/chien_nam_p1_*.txt`, mẫu từ M0, chỉ thay phần trang phục. Tham chiếu 1 = ảnh rig cũ đúng hướng; tham chiếu 2 = bản phác.
2. **Căn khung** (`tools/prep.py`): IoU thân 0,929 / 0,983 / 0,939. IoU thấp hơn M0 vì áo vải hẹp hơn giáp cũ; tay, chân, đầu vẫn nằm trong đa giác spec.
3. **Tách lớp** (`tools/split.py`, bản copy của `gear/tools/split_helm.py`):
   - Chỉnh tông `steel=False` (không có dải thép, để vải be không bị kéo sang xám). Viền đỏ: bão hoà ×1,25, sáng ×1,0, vì khăn đỏ là mảng lớn, tăng sáng thì thành đỏ cam chói.
   - Mặt = mọi mảng da lớn hơn 1500 px.
   - Hướng side: đuôi khăn rủ sau gáy (x < 335) vẫn thuộc lớp khăn.
   - Hướng up: cả đầu thuộc lớp khăn, nên sheet giáp không có 2 tai rời.
   - Không thu nhỏ khăn.
4. **Spec** (`specs/gear_common.py`, bản copy): hướng side P1 vẽ bù vùng thân sau tay gần bằng **màu vải nâu lấy mẫu (540, 860)** thay vì inpaint. Inpaint ở đó loang đỏ từ dây lưng và viền gấu thành mảng đỏ khi tay vung.
5. **Render và đóng gói:**
   - Render Godot bằng project riêng `godot/` với 6 biến thể: face, full, hair, dao (xem trước), mask a/b (lớp fg).
   - `tools/layers.py`: lớp khăn lấy bằng hiệu ảnh.
   - `tools/fg_layer.py`, `tools/preview.py`: bản copy, đổi tham số sang P1.

## Kiểm tra
- 0 màu ngoài §6 ở mọi file, cả 1x và @2x.
- Không chạm mép, không mảnh rời. Riêng các bản mask/dao side/die#5 chạm mép, như M0; các bản đó không giao.
- Đáy idle y = 119 ở cả 3 hướng.
- Cao khi có khăn: 97 / 96 / 95 px.
- IoU Godot/Python thấp nhất 0,9991.
- **Ghép giáp + khăn so với bản full:** lệch 324 / 674 / 381 px ở 1x, chỉ ở pixel mép khử răng cưa.
- **Ghép giáp P1 + tóc chung so với bản render đầu gốc:** lệch về màu (tóc chung lấy theo mặt P3, nên mặt P1 lộ qua lỗ). Phóng to thì chỉ khác vài pixel bóng mặt, không thấy viền hay lỗ hổng.
- **So với sheet cũ:** đáy 119/119. Lệch tâm thân trung bình 0,13–0,30 px, tối đa 0,79 px. IoU thân trung bình 0,96–0,98.

## Cần AD xem
- **Khăn vấn che búi tóc không hết** (ảnh AI giữ búi lộ). Nhận diện vẫn rõ.
- **Lớp tóc chung hướng up khác bản gốc vài pixel** quanh tai.
