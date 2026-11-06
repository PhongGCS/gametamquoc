# quai_v3b — ghi chú

## Giao
| mã | loại | sheet 1x (client/assets/sprites) | ô / pivot | hàng |
|---|---|---|---|---|
| mon_ly_giac | elite | mon_ly_giac_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_hoa_hung | elite | mon_hoa_hung_{down,up,side}.png 1024×768 | 128×128 / (64,120) | idle4 walk6 atk6 hurt2 dead6 skill8 |
| mon_tay_luong_ky | HR kỵ binh | mon_tay_luong_ky_{down,up,side}.png 960×640 | 160×128 / (80,120) | idle4 walk6 attack6 hurt2 die6 (không skill) |

Mục sprites_entries.json: 9 mục (3 hướng × 3 mã). HR ghi tối thiểu {"cell":[160,128],"pivot":[80,120]} (5 hàng mặc định MON_ROWS).

## mon_tay_luong_ky
- Sheet ghép: người (specs/hr_tlk_nguoi.py, rig tay_luong_binh, thương, chân ngồi) + ngựa (specs/hr_tlk_ngua.py, Ngựa Ô art/mount)
  -> tools/hr_compose.py (hông người = điểm yên mỗi frame, lớp phủ đầu/mông ngựa, thu 0.8) -> art/mount/tools/assemble.py.
- Chạy: `sh tools/hr.sh` (Python, bản giao) / `sh tools/hr.sh godot` (đối chiếu, ra work/hr_godot).
- Sửa hr_compose: frame nào đáy thấp hơn đáy idle (die ngựa ngã ở side lòi 1 px) thì nâng lên cho đáy = đáy idle.
- §10: 0 màu ngoài §6 (1x + @2x), idle cao 109–113, đáy idle/walk/hurt 119, 0 chạm mép, 0 mảnh rời; side quay phải.
- Godot 1 lượt (người + ngựa, ghép work/hr_godot): IoU min 0.9998 cả 3 hướng (14 frame/hướng).
- Ảnh duyệt: preview/preview_mon_tay_luong_ky.png (cạnh hero P1).

## Credit
Sổ K2:gd2-quai_v3b: 18 (6 ảnh nano × 3, sửa rig ly_giac/hoa_hung). mon_tay_luong_ky: 0 credit.
