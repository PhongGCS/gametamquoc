# Giáp P1 Bố Y — Thần Xạ nữ (`cung_nu`), nhánh D-cung_nu

Ngày 2026-11-05. Quy trình giống B-cung (`gear/B/cung/notes.md`), tool / spec chép sang thư mục này rồi đổi sang `hero_cung_nu`.
**Credit theo sổ: 27/27**: 3 ảnh pro, không phác. Tham chiếu 2 là ảnh pro giáp P1 nam (`gear/B/cung/source/raw/cung_nam_p1_down_v1.png`), dùng làm thiết kế áo. Không phải làm lại ảnh nào.

## Giao (client/assets/sprites, 1x)
| File | Nội dung |
|---|---|
| `hero_cung_nu_p1_{down,side,up}.png` | Sheet giáp P1 (9 hàng × 6, ô 128, pivot 64,120). Đầu có mặt, tóc dưới khăn và bím tóc. Ống tên thuộc sheet giáp. |
| `helm_cung_p1_nu_{dir}.png` | Lớp khăn vấn bản **nữ**, kèm đuôi khăn. Tên có hậu tố `_nu` vì khăn nam (`helm_cung_p1`) quấn cả má, không ghép được với tóc nữ. Client nên lấy `helm_<hệ>_p<n>_nu` nếu có, không thì dùng bản chung. |
| `hair_cung_nu_{dir}.png` | Đầu gốc không mũ: tóc đen, băng đô xanh. |
| `hero_cung_nu_p1_fg_{dir}.png` | Bộ phận đè lên vũ khí, lấy bằng khối vuông nên dùng cho cả cung lẫn nỏ. |

Thứ tự vẽ như M0. Bước tiếp theo cần làm: anchor cho `cung_nu` (hiện `hand_anchor.json` mới có `classes.cung` lấy từ rig nam). Bản nữ dùng spec riêng, tay cầm ở toạ độ khác.

## Thiết kế
- Áo vải thô ngắn nâu đất / be, viền **xanh lá** ở cổ, cổ tay, gấu. Dây thừng ở hông, quấn vải ống tay, ống chân.
- Khăn be viền xanh trùm đỉnh và sau đầu, 2 đuôi buộc sau gáy; bím tóc dài thò ra dưới khăn.
- Hướng up chỉ còn mảng tóc nhỏ quanh nút khăn và bím tóc, tránh được lỗi "mảng đen lớn sau đầu" của bản nam.

## Kiểm tra (đo bằng máy)
- **Căn khung:** IoU thân down 0,964 / side 0,987 / up 0,986. Down và up dời lên 1 px cho đáy trùng gốc chân cũ (1127 / 1094).
- **Màu, mép, đáy:**
  - 0 màu ngoài §6 ở mọi lớp, cả 1x và @2x.
  - Sheet giáp / khăn / tóc / fg không chạm mép.
  - Đáy idle y = 119 ở cả 3 hướng.
  - Cao idle: 96–98 px khi có khăn, 96 px khi có tóc gốc.
- **Godot / Python:** IoU ≥ 0,998.
- **Ghép lại so với bản render đầy đủ:** lệch 148–439 px ở 1x (mép khử răng cưa).
- **Cũ / mới (phần thân):** lệch tâm trung bình ≤ 0,14 px, tối đa 1,8 px; IoU trung bình 0,984–0,993.
- **Mảnh rời ở sheet giáp up, `ride_walk#0` và `#3` (~117 px):** đây là tóc dưới khăn. Ghép với lớp khăn thì đúng bằng bản render đầy đủ, bản này không có mảnh rời; ghép với lớp tóc cũng bị che gần hết. Sheet giáp không bao giờ hiện một mình.
- **Bản nội bộ `maska / maskb / maskonly`:** chạm mép ở side `cast#5`, chỉ dùng để lấy lớp fg, không giao.

Ảnh duyệt:
- `preview_p1_cung_nu.png`
- `preview_overlay_p1.png`
- `preview/*.gif`
