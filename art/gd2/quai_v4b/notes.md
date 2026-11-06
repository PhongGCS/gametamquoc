# quai_v4b — ghi chú (vùng 4: tinh anh + kỵ binh HR)

## Giao
| mã | loại | sheet 1x (client/assets/sprites) | ô / pivot | hàng |
|---|---|---|---|---|
| mon_cao_thuan | tinh anh, cấp 80 | mon_cao_thuan_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_tran_cung | tinh anh, cấp 83 | mon_tran_cung_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_tinh_chau_lang_ky | HR kỵ binh, cấp 71 | mon_tinh_chau_lang_ky_{down,up,side}.png 960×640 | 160×128 / (80,120) | idle4 walk6 attack6 hurt2 die6 (không skill) |

sprites_entries.json: 9 mục (tinh anh có `rows` + skill; HR ghi `{"cell":[160,128],"pivot":[80,120]}`).
Tool/spec chép từ quai_v3b (đổi đường dẫn). Spec quái thường gốc đọc từ `quai_v3/specs` (chỉ đọc).

## mon_cao_thuan (tướng Hãm Trận Doanh)
- Rig = mon_thiet_ve_dong_gia + ảnh nano sửa (giáp sắt đen dây đỏ sẫm, mũ tua đỏ sẫm, ria + râu ngắn) căn về khung gốc (tools/align.py, IoU thân 0,96–0,999).
- Khiên Hãm Trận chữ 陷 (font OFL LXGW WenKai TC) vẽ script `tools/acc4.py`, gắn xương mới `shield` (con của tay không cầm vũ khí;
  `elite_common.derive` thêm `add_bones` + lớp có xương riêng). Vũ khí thương w_thuong. Đòn: đâm thương.
- Skill `skill_shield` "xung phong khiên" 8f: thủ khiên → lao tới (walk nhanh, khiên đẩy ra trước/phóng to ở down) → frame 6 húc khiên → thu.
- §10: idle cao 97–103, đáy idle 119, 0 màu ngoài bảng, 0 chạm mép/mảnh rời. Godot IoU min 0,9998.

## mon_tran_cung (mưu sĩ)
- Rig = mon_hoan_quan (áo văn quan) + ảnh nano sửa (mũ nho sĩ đen búi tóc, áo xanh lam đậm #1F4E5F viền vàng, ria + râu dê).
  up lần 1 nano vẽ nhầm mặt trước → vẽ lại 1 lần (đúng).
- Quạt lông vũ vẽ script (`tools/acc4.py` → work/rgba/w_quat.png), cầm như vũ khí (0,44 thân). Đòn: phẩy quạt (chop).
- Skill `skill_cast` "phép" 8f: nâng quạt → giơ lên trời, người nhón lên → phẩy xuống (frame 6 = trúng) → thu. Không vẽ hiệu ứng phép trong sheet (client dùng fx).
- §10: idle cao 92–97, đáy idle 119, 0 màu ngoài bảng, 0 chạm mép/mảnh rời. Godot IoU min 0,9997.

## mon_tinh_chau_lang_ky (HR)
- Người: specs/hr_lk_nguoi.py = rig tay_luong_binh + ảnh nano lang kỵ (mũ trùm đầu sói xám, khoác lông sói, giáp da đen viền đỏ sẫm), thương, chân ngồi.
  Ngựa: specs/hr_lk_ngua.py = rig Ngựa Nâu art/mount (khác Ngựa Ô của tay_luong_ky). Chạy: `sh tools/hr.sh` (Python, bản giao) / `sh tools/hr.sh godot`.
- Sửa `tools/hr_compose.py` (AD chê ngựa bị người che): ở down/up người thu RS=0,84 quanh hông; down dịch người lên 14 px (4x) → đầu + ngực ngựa lộ rõ;
  up dịch xuống 10 px → mông + đuôi + chân ngựa rõ. K tổng giữ 0,8 (0,84 làm side chạm mép trên).
- §10: idle cao 104–106 / 99–101 / 111–113 (down/up/side), đáy idle 119, 0 màu ngoài bảng, 0 chạm mép/mảnh rời, side quay phải.
  Godot (người + ngựa, ghép work/hr_godot): IoU min 0,9995 / 0,9988 / 0,9996.

## Ảnh duyệt
- `preview_quai_v4b.png` (3 món × 3 hướng, hàng chính + skill, cạnh hero P1); từng món: preview/preview_<mã>.png; GIF từng hàng: preview/<mã>_<hàng>.gif.

## Credit
Sổ K2:gd2-quai_v4b: 30 (10 nano × 3: cao_thuan 3, tran_cung 3 + vẽ lại up 1, lang_ky 3). Không dùng pro.

## AD cần xem
- cao_thuan up: ảnh nano hơi lộ má/ria bên phải (3/4 sau) — chấp nhận. Up skill: khiên khuất sau thân.
- lang_ky down: người bị đầu ngựa che phần ngực (đổi lại ngựa lộ rõ) — xem có vừa ý không.
- tran_cung side skill frame 0–1: quạt vung ra sau (lấy đà).
