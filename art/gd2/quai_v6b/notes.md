# quai_v6b — ghi chú (vùng 6: 2 tinh anh quân Tào + kỵ binh HR Hổ Báo kỵ)

## Giao
| mã | loại | sheet 1x (client/assets/sprites) | ô / pivot | hàng |
|---|---|---|---|---|
| mon_ha_hau_don | tinh anh, cấp 127 | mon_ha_hau_don_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_hua_chu | tinh anh, cấp 135 | mon_hua_chu_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_ho_bao_ky | HR kỵ binh, cấp 129 | mon_ho_bao_ky_{down,up,side}.png 960×640 | 160×128 / (80,120) | idle4 walk6 attack6 hurt2 die6 (không skill) |

sprites_entries.json: 9 mục (tinh anh `rows` + skill [5,8]; HR `{"cell":[160,128],"pivot":[80,120]}`). Tên file chưa có trong client trước khi chép.
Tool/spec chép từ quai_v5b (đổi đường dẫn). Spec gốc chỉ đọc: `quai_v3/specs/mon_thiet_ve_dong_gia.py`, `quai_v1v2/specs/mon_luc_si_khan_vang.py`, `mount/specs/mount_common.py`.
Chạy: `sh tools/b.sh mon_ha_hau_don|mon_hua_chu` (Python, bản giao), `sh tools/hr.sh` (HR), `sh tools/godot_all.sh` (Godot đối chiếu, nền).

## mon_ha_hau_don (Hạ Hầu Đôn)
- Rig = mon_thiet_ve_dong_gia + ảnh nano sửa: mũ thép xám chì chùm lông đen, giáp lá xám thép dây đen, áo lót lam đen, vai đen viền thép, râu đen ngắn. Căn tools/align.py (IoU thân 0,968–0,991).
- **Băng bịt mắt = MẮT PHẢI của nhân vật** (side quay phải thấy mắt phải): down = mắt bên TRÁI ảnh; side = mắt nhìn thấy; up = dây băng buộc sau gáy. Nhất quán 3 hướng.
- Vũ khí thương cán đen `w_thuong_den` (w_thuong đổi cán đỏ → đen, tools/recolor_wpn.py — tránh đỏ Thục). Đòn đâm (thrust). Skill `skill_charge` "xung phong" 8f (lùi lấy đà → lao tới → đâm, frame 6 trúng).
- §10: 0 ngoài bảng, idle cao 96–101, đáy idle 119, 0 chạm mép/mảnh rời. Godot IoU min 0,9998.

## mon_hua_chu (Hứa Chử)
- Rig = mon_luc_si_khan_vang (quai_v1v2, chỉ đọc; nạp bằng importlib, tách h_common v1v2 khỏi h_common nhánh) + ảnh nano: béo cởi trần, đầu cạo búi tó, râu đen, giáp vai sơn đen ở **vai PHẢI** nhân vật + dây da chéo, đai đen khoá thép, quần lam đen, bỏ hẳn khăn vàng. height_px 99 (luc_si 94; 104 chạm mép ô khi vung chùy).
- Ảnh down: nano 2 lần đều đặt giáp vai sai vai, lần 3 (cuối) xoá giáp → ghép 0 credit tools/pauldron.py (giáp vai cắt từ down2, lật gương, đặt lên vai phải = bên trái ảnh, vẽ râu đè lại). Dây da chéo ở down vẫn đi từ vai kia (vết ghép) — AD xem.
- Vũ khí chùy gai gỗ w_club_v1 (như lực sĩ). Đòn bổ chùy (attack luc_si). Skill "vồ đập đất" 8f: nhún → bật lên (thấp, không chạm mép) → giáng chùy (frame 4 trúng) → rung → thu. Die down nhấc gốc 3–8 px (nằm ngửa lòi đáy ô).
- §10: 0 ngoài bảng, idle cao 101–105, đáy idle 119 (up: feet_y +10 px nguồn), 0 chạm mép/mảnh rời. Godot IoU min 0,9998.

## mon_ho_bao_ky (Hổ Báo kỵ, HR)
- Người: specs/hr_hb_nguoi.py = rig tay_luong_binh + ảnh nano Hổ Báo (mũ thép đen chùm lông đen, giáp lá đen dây đen, khoác da báo vàng đốm nâu), chân ngồi quần lam đen/ủng đen. Thương cán đen, đòn đâm (thrust).
  Side: áo da báo làm align lệch → tools/align_m.py (chấm IoU bỏ vùng áo choàng sau lưng), thân 0,83.
- Ngựa: specs/hr_hb_ngua.py = rig Ngựa Nâu + ảnh **NGỰA HẮC** (tools/recolor_den.py: lông đen ẤM #2B2321/#463C3A/#6E6A62, bờm/đuôi đen lạnh #2B2A30, chăn lam đậm Tào #1F4E5F, khoá đồng, giữ đốm trắng trán) — khác Ngựa Ô (đen ánh xanh, chăn xám) của tay_luong_ky.
- Ghép tools/hr_compose.py bản v4b (down/up người thu + dịch → ngựa lộ rõ), K 0,8.
- §10: 0 ngoài bảng, idle cao 104–106 / 102–104 / 112–114 (down/up/side), đáy idle 119, 0 chạm mép/mảnh rời, side quay phải. Godot IoU min người 0,9997, ngựa 0,9998.

## Kiểm tím Độc (BRIEF_GD2C)
tools/fix_purple.py (họ #5A2E8F: gốc + bóng + sáng) → màu §6 gần nhất ngoài tím. 1x trước: ha_hau 6/3/4 (down/up/side), ho_bao 0/0/1, hua_chu 0 → sau 0 cả 9 sheet. @2x: 108 / 35 / 0 → 0.

## Render
Bản giao = render Python; Godot (render_locked, tools/godot_all.sh) chỉ đối chiếu IoU ≥ 0,9997.

## Ảnh duyệt
`preview_quai_v6b.png` (3 món × 3 hướng cạnh hero P1, có hàng skill); từng món preview/preview_<mã>.png; GIF từng hàng preview/<mã>_<hàng>.gif.

## Credit
Sổ K2:gd2-quai_v6b: 33 thật (11 nano × 3: 9 ảnh + 2 vẽ lại hua_chu down). 9 dòng 'lỗi' 16:44 = lỗi đường dẫn prompt, node chết trước khi gọi API (0 credit thật; luồng chính đã bù ngân sách 50 → 77). Ngựa Hắc, thương đen, ghép giáp vai: 0 credit.

## AD cần xem
- hua_chu down: giáp vai ghép tay (lật từ ảnh khác), dây da chéo chưa nối đúng vào giáp vai.
- ha_hau_don vẫn còn viền đồng nhỏ trên giáp (từ rig thiet_ve); cùng rig/thương/skill xung phong với Văn Sửu (vùng 5) — khác ở màu xám đen, băng mắt, cán thương đen.
- ho_bao_ky tổng thể tối (người + ngựa đen) trên nền tối có thể khó nhìn; chùm lông mũ ngắn (nano không vẽ chùm cao).
