# quai_v1b — notes

Credit thật: 0 (toàn bộ rig/script).

| món | họ | file | ghi chú |
|---|---|---|---|
| lon_rung | Q | mon_lon_rung_{down,up,side} | Godot IoU min 0,9996 |
| son_tac_dau_muc | H tinh anh | mon_son_tac_dau_muc_* | skill 8 'Bổ Sơn', IoU 0,9997 |
| gau_nau | Q | mon_gau_nau_* | cao 66, IoU 0,9998 |
| khan_vang_phu_thuy | H tinh anh | mon_khan_vang_phu_thuy_* | fx dùng fx_mon_bua_bay/no có sẵn, IoU 0,9997 |
| khan_vang_ky_binh | HR tinh anh | mon_khan_vang_ky_binh_* | xem dưới |

## mon_khan_vang_ky_binh (HR tinh anh)
- Cách làm: rig ngựa `specs_hr/hr_kv_ngua.py` (mount_common + chăn vàng; thêm attack/hurt/die/skill 'xung phong'),
  rig người `specs_hr/hr_kv_nguoi.py` (khăn vàng ngồi yên, đâm giáo / gục / xung phong). `tools/hr_compose.py` ghép người
  lên điểm yên từng frame (HR_SADDLE tính lại từ hàm anim: root + body x/y, body r), lớp downfg/upfg (đầu / mông ngựa) đè lên người;
  thu S=0,72 quanh gốc chân → assemble ô 160×128, pivot (80,120), 6 hàng (idle4 walk6 atk6 hurt2 die6 skill8) = 1280×768.
  Chạy lại: `sh tools/hr_run.sh` (python) / `sh tools/hr_run.sh godot` (render_locked).
- Sửa: down/attack frame 3–5 móng lòi đáy 1px @1x → chuyển phần hạ thân từ root sang body (móng đứng yên).
- §10 (tools/qc.py --cell=160x128 --pivot=80,120): 0 màu ngoài §6, 0 chạm mép, 0 mảnh rời, đáy idle 119 cả 3 hướng,
  đáy mọi hàng (trừ die) ≤119, idle cao 96–97 (down/up), 101–102 (side); side quay phải.
- Godot đối chiếu: CHƯA chạy cho kỵ binh (không bắt buộc) — tồn nếu AD cần IoU.
- Ảnh duyệt: preview/duyet_mon_khan_vang_ky_binh.png (cạnh hero chien_nam P1).
- AD cần xem: frame die (người gục trên lưng ngựa) và skill (giáo chĩa ngang) ở hướng side.
