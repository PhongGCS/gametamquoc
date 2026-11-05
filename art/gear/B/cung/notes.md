# Giáp P1 Bố Y — Thần Xạ nam (`cung_nam`), nhánh B-cung

Ngày: 2026-11-05. Quy trình giống M0 (`art/gear/notes.md`).
**Credit theo sổ: 30/30.**
- Phác 1 ảnh nano-banana: 3.
- 3 ảnh pro: 27.
- Dòng 0 trong sổ là lần gọi hỏng vì đường dẫn prompt; lần đó chưa gọi API.

## Giao (client/assets/sprites, 1x)

| File | Nội dung |
|---|---|
| `hero_cung_nam_p1_{down,side,up}.png` | Sheet giáp P1, cùng lưới với hero cũ (9 hàng × 6, ô 128, pivot giữa chân cách đáy 8 px). Đầu chỉ có mặt và tóc gáy; **ống tên sau lưng thuộc sheet giáp**. |
| `helm_cung_p1_{dir}.png` | Lớp khăn vấn P1 (lớp "mũ"). Gồm cả 2 đuôi khăn. |
| `hair_cung_nam_{dir}.png` | Lớp đầu gốc không mũ: búi tóc + khăn xanh của hero cũ. |
| `hero_cung_nam_p1_fg_{dir}.png` | Bộ phận đè lên vũ khí. Lấy bằng khối vuông, nên dùng cho cả cung lẫn nỏ. |

Thứ tự vẽ giống M0: sheet giáp → mũ/tóc → vũ khí → fg → mũ/tóc theo `helm_over_weapon`. Anchor cho cung do nhánh A làm.

Mục `sprites.json`: `sprites_entries.json` (để luồng chính gộp).

Ảnh duyệt:
- `preview_p1_cung_nam.png`: cầm cung gốc, có cột hero cũ, có hàng các lớp.
- `preview_overlay_p1.png`: viền sheet cũ đỏ, vạch y = 119.
- `preview/*.gif`: 27 file + 3 file `nohelm`.

## Thiết kế
Áo vải thô ngắn nâu đất / be, viền **xanh lá** (màu hệ cung) ở cổ, cổ tay, gấu áo. Dây thừng ở hông, quấn vải ống tay và ống chân, giày vải nâu. Khăn vấn be có viền xanh, buộc 2 đuôi sau gáy. Ống tên giữ nguyên như ảnh gốc.

Tông màu (`tools/tone.py`, chép từ gear/tools):
- P1 không ánh xạ dải thép.
- Chỉ tăng bão hoà / sáng viền xanh lá (dải màu 85°–170°, ×1,25 / ×1,12).

## Cách làm
Spec và tool nằm trong `gear/B/cung/{tools,specs}`, `RIG_GODOT=gear/B/cung/godot`.

1. `tools/prep.py`: tách nền, căn theo ảnh rig gốc (`buoc2/work/rgba/cung_nam_{down,side}_rig_v1`, `up_rig_v2`). IoU thân: down 0,965 / side 0,980 / up 0,983.
2. `tools/split.py`: tách khăn. Điểm khác M0:
   - Mọi pixel da đều là mặt (thêm điều kiện r − g > 35 và độ sáng ≥ 200, vì vải be rất giống màu da).
   - Nét tối chỉ tính là khăn khi sát khăn (≤ 8 px) hoặc sát mép ngoài. Nhờ vậy tóc đen sau gáy nằm ở lớp nền.
   - Vùng EXTRA đưa đuôi khăn thò ra ngoài đa giác `head` vào lớp khăn; mảng khăn rời cách tối đa 45 px vẫn tính là khăn.
   - Hướng side: giày P1 vẽ thấp hơn 2 px, nên dời ảnh lên để đáy = 1111, đúng gốc chân cũ.
3. Spec `specs/cung_common.py` và 7 biến thể (`face/full/hair/bow/maska/maskb/maskonly`):
   - dùng `fig_h` / `feet_y` của ảnh gốc;
   - bật **`crop_full`** (khoá tuỳ chọn trong `rig_build.py`, nhánh khác đã thêm). Thiếu khoá này, khung bao thân khác nhau giữa các biến thể (do đuôi khăn) làm lệch lưới lấy mẫu, sinh lốm đốm ở lớp khăn/tóc.
4. `tools/post.py`: tách lớp bằng hiệu ảnh, lấy lớp fg, kiểm tra, làm preview và GIF.
   - Lớp fg: vùng khối = pixel màu A ở bản `maskonly`; bị che = trong vùng khối mà `maska` == `maskb`.

## Kiểm tra (đo bằng máy)
- **Màu:** 0 màu ngoài bảng §6 ở mọi lớp, cả 1x và @2x.
- **Mép ô:** sheet giáp / khăn / tóc không chạm mép.
- **Đáy và chiều cao:** đáy idle y = 119 ở cả 3 hướng. Chiều cao khi có khăn 91–93 px (khăn thấp hơn búi tóc); khi có tóc gốc 96 px.
- **Godot với Python:** IoU ≥ 0,9992.
- **Ghép lại so với bản render đầy đủ:** lệch 42–225 px ở 1x (mép khử răng cưa).
- **Cũ/mới (phần thân):** lệch tâm trung bình ≤ 0,13 px, tối đa 1,08 px; IoU trung bình 0,985–0,993.

## Cần AD xem
- **Hướng up:** tóc đen sau gáy dưới khăn cùng 2 đuôi khăn ở 1x trông như một mảng đen lớn sau đầu. Đây là cách ảnh gốc P1 vẽ (khăn chỉ trùm đỉnh đầu).
- **Lớp khăn chưa dùng chung được cho nữ:** tóc gáy nằm ở sheet giáp nam. Lớp khăn chỉ có vải và viền; khăn hướng down quấn cả 2 bên má như mũ trùm.
- **Bản xem trước `maska/maskb/maskonly` hướng side, cast#5:** khối vuông chạm mép phải. Đây chỉ là bản nội bộ để lấy lớp fg, không ảnh hưởng sheet giao.
