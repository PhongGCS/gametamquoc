# quai_v7b — ghi chú (vùng 7: tinh anh Trương Nhiệm + kỵ binh HR tinh anh Hạ Hầu Uyên)

## Giao
| mã | loại | sheet 1x (client/assets/sprites) | ô / pivot | hàng |
|---|---|---|---|---|
| mon_truong_nhiem | tinh anh H tầm xa, cấp 156 | mon_truong_nhiem_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_ha_hau_uyen | HR TINH ANH, cấp 172 | mon_ha_hau_uyen_{down,up,side}.png 1280×768 | 160×128 / (80,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |

sprites_entries.json: 6 mục (cả hai có `rows` + skill [5,8]; HR thêm cell 160×128, pivot 80,120). Trước khi chép, client chưa có file nào trùng tên.
Tool/spec chép từ quai_v6b (đã đổi đường dẫn), spec cung thủ chép từ quai_v6. Chạy: `sh tools/b.sh mon_truong_nhiem`, `sh tools/hr.sh` (Python, bản giao), `sh tools/godot_all.sh` (Godot đối chiếu, chạy nền).

## mon_truong_nhiem (Trương Nhiệm)
- Rig = mon_cung_thu_chien_thuyen (quai_v6) + ảnh nano sửa: mũ đồng tua lục, giáp lục viền đồng, dây da nâu, giữ ống tên sau lưng. Căn bằng tools/align.py (IoU thân 0,946 / 0,986 / 0,947 cho down/up/side). Cỡ người và gốc chân khoá theo ảnh rig gốc (lock_size).
- Cung w_bow. Attack = `bow_shoot`, bắn ở frame 4, client sinh `fx_mon_mui_ten` có sẵn.
- Skill `sky_volley` "mưa tên" 8f: giương cung chếch lên trời → bắn loạt 1 ở frame 4 → kéo nhanh → bắn loạt 2 ở frame 6 (trúng) → hạ cung. Ở down/up cung giơ chếch ra ngoài vai, ở side người ngả ra sau.
- §10: 0 màu ngoài bảng, idle cao 101–106, đáy idle 119, 0 chạm mép, 0 mảnh rời. Godot IoU min 0,9998.

## mon_ha_hau_uyen (Hạ Hầu Uyên, HR)
- Người: specs/hr_hhu_nguoi.py = rig tay_luong_binh + ảnh nano: mũ và giáp đen viền vàng, khăn choàng vai đỏ sẫm ngắn. Chân ngồi màu đen. Khăn choàng làm IoU căn thấp: down 0,84, up 0,94, side 0,88.
  Đại đao w_dai_dao (0,70). Attack = bổ đao (chop). Riêng side, frame 3–5 chém NGANG tới trước đầu ngựa (`fwd_cut`) để đao không bị thân ngựa che.
  Skill `r_skill` "xung phong chém" 8f: giơ đao → lao tới, người chúi về trước → chém ở frame 6 (trúng) → thu đao.
- Ngựa: specs/hr_hhu_ngua.py = rig Ngựa Nâu, ảnh là **NGỰA BẠCH CHẤM** (tools/recolor_bach.py, 0 credit):
  - lông trắng xám #B7AFA0 / #D8D2C4 / #EFE8D8, chấm tròn xám thép #9AA3AD;
  - bờm, đuôi và móng #5E6670; chăn đen Ngụy #2B2A30; khoá vàng #D4A537;
  - khác Ngựa Ô, Ngựa Nâu, Ngựa Xám và Ngựa Hắc của 4 kỵ binh trước.
  Skill ngựa 8f: chồm lấy đà → phi nước đại (chân xoải ×1,35) → dồn tới → về thế.
- Ghép bằng tools/hr_compose.py bản v4b (người thu 0,84 ở down/up, ngựa lộ rõ), K 0,8. assemble mount ra 6 hàng × 8 cột.
- §10: 0 màu ngoài bảng; idle cao 106–108 / 103–104 / 114–116 (down/up/side); đáy idle 119; 0 chạm mép, 0 mảnh rời; side quay phải. Godot IoU min: người 0,9996, ngựa 0,9998.

## Kiểm tím Độc (tools/fix_purple.py)
| sheet | 1x trước → sau | @2x trước → sau |
|---|---|---|
| truong_nhiem down / up / side | 0 / 5 / 0 → 0 | 0 / 14 / 0 → 0 |
| ha_hau_uyen (khăn đỏ sẫm) | 0 | 0 |

## Render
Bản giao là bản render Python. Godot (render_locked, lấy được khoá ngay) chỉ dùng để đối chiếu IoU.

## Ảnh duyệt
- `preview_quai_v7b.png`: 2 món × 3 hướng cạnh hero P1, có hàng skill.
- `preview/preview_<mã>.png`.
- GIF từng hàng: `preview/<mã>_<hàng>.gif`.

## Credit
Sổ K2:gd2-quai_v7b: 18 (6 nano × 3), không vẽ lại, không pro. Ngựa Bạch, cung, đao: 0 credit.

## AD cần xem
- ha_hau_uyen down: đầu ngựa che ngực và râu người cưỡi, giống các HR trước.
- ha_hau_uyen side: lưỡi đao ở frame chém (attack 4–5, skill 6) nhỏ, nằm trên cổ ngựa.
- ha_hau_uyen: chấm ngựa Bạch ở 1x chỉ còn 2–4 px.
- truong_nhiem skill down/up: cung giương chếch ra ngoài vai, không chĩa thẳng lên trời, để không che mặt.
